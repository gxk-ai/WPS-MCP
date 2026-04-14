"""
WPS MCP Server core implementation.

Handles MCP protocol communication and tool dispatch.
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .config import Config
from .session.manager import SessionManager
from .tools.catalog import ToolCatalog
from .skills.generator import SkillGenerator


logger = logging.getLogger(__name__)


class WpsMcpServer:
    """WPS MCP Server implementation."""

    def __init__(self, config: Config):
        """Initialize WPS MCP Server."""
        self.config = config
        self.server = Server("wps-mcp-server")
        self.session_manager: Optional[SessionManager] = None
        self.tool_catalog: Optional[ToolCatalog] = None
        self.skill_generator: Optional[SkillGenerator] = None
        self._running = False
        self._setup_handlers()

    def _setup_handlers(self) -> None:
        """Setup MCP handlers using decorators."""

        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """Return list of available tools."""
            if self.tool_catalog is None:
                return []
            return self.tool_catalog.list_tools()

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Execute a tool and return result."""
            if self.tool_catalog is None:
                return [TextContent(type="text", text=json.dumps({"error": "Server not initialized"}))]

            try:
                result = await self.tool_catalog.call(name, arguments)
                return [TextContent(type="text", text=result)]
            except Exception as e:
                logger.error(f"Tool {name} failed: {e}")
                return [TextContent(type="text", text=json.dumps({
                    "error": str(e),
                    "tool": name,
                    "arguments": arguments
                }, indent=2))]

        # Store references for later use
        self._list_tools_handler = list_tools
        self._call_tool_handler = call_tool

    async def run(self) -> None:
        """Run the MCP server."""
        logger.info(f"Starting WPS MCP Server with config: {self.config}")

        # Initialize components
        self.session_manager = SessionManager(self.config)
        self.skill_generator = SkillGenerator(self.config.skill_dir)
        self.tool_catalog = ToolCatalog(
            self.session_manager,
            self.skill_generator,
            self.config
        )

        self._running = True

        # Run stdio server
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )

    def shutdown(self) -> None:
        """Clean shutdown of server."""
        logger.info("Shutting down WPS MCP Server")
        self._running = False
        if self.session_manager:
            self.session_manager.close_all()