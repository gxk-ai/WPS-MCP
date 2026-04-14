"""
Tests for MCP tools.
"""

import pytest
import json
from unittest.mock import MagicMock, AsyncMock


class TestToolCatalog:
    """Tests for ToolCatalog."""

    def test_catalog_init(self):
        """Test ToolCatalog initialization."""
        from wps_mcp_server.tools.catalog import ToolCatalog

        mock_session_manager = MagicMock()
        mock_skill_generator = MagicMock()
        mock_config = MagicMock()

        catalog = ToolCatalog(
            mock_session_manager,
            mock_skill_generator,
            mock_config
        )

        assert catalog.tools is not None
        assert len(catalog.tools) > 0

    def test_list_tools(self):
        """Test list_tools method."""
        from wps_mcp_server.tools.catalog import ToolCatalog

        mock_session_manager = MagicMock()
        mock_skill_generator = MagicMock()
        mock_config = MagicMock()

        catalog = ToolCatalog(
            mock_session_manager,
            mock_skill_generator,
            mock_config
        )

        tools = catalog.list_tools()

        assert isinstance(tools, list)

    def test_has_detect_environment_tool(self):
        """Test that detect_wps_environment tool exists."""
        from wps_mcp_server.tools.catalog import ToolCatalog

        mock_session_manager = MagicMock()
        mock_skill_generator = MagicMock()
        mock_config = MagicMock()

        catalog = ToolCatalog(
            mock_session_manager,
            mock_skill_generator,
            mock_config
        )

        tool_names = [t.name for t in catalog.list_tools()]
        assert "detect_wps_environment" in tool_names

    def test_has_document_tools(self):
        """Test that document tools exist."""
        from wps_mcp_server.tools.catalog import ToolCatalog

        mock_session_manager = MagicMock()
        mock_skill_generator = MagicMock()
        mock_config = MagicMock()

        catalog = ToolCatalog(
            mock_session_manager,
            mock_skill_generator,
            mock_config
        )

        tool_names = [t.name for t in catalog.list_tools()]

        expected_tools = [
            "open_document",
            "create_document",
            "read_document_content",
            "write_document_content",
            "save_document",
            "close_document",
        ]

        for tool in expected_tools:
            assert tool in tool_names

    @pytest.mark.asyncio
    async def test_detect_environment_tool_call(self):
        """Test detect_wps_environment tool execution."""
        from wps_mcp_server.tools.catalog import ToolCatalog

        mock_session_manager = MagicMock()
        mock_skill_generator = MagicMock()
        mock_config = MagicMock()

        catalog = ToolCatalog(
            mock_session_manager,
            mock_skill_generator,
            mock_config
        )

        result = await catalog.call("detect_wps_environment", {})

        assert isinstance(result, str)
        data = json.loads(result)
        assert "tool" in data
        assert data["tool"] == "detect_wps_environment"


class TestToolHandlers:
    """Tests for individual tool handlers."""

    @pytest.mark.asyncio
    async def test_list_sessions(self):
        """Test list_sessions tool."""
        from wps_mcp_server.tools.catalog import ToolCatalog

        mock_session_manager = MagicMock()
        mock_session_manager.list_sessions.return_value = []
        mock_skill_generator = MagicMock()
        mock_config = MagicMock()

        catalog = ToolCatalog(
            mock_session_manager,
            mock_skill_generator,
            mock_config
        )

        result = await catalog.call("list_sessions", {})

        data = json.loads(result)
        assert "sessions" in data
        assert "count" in data