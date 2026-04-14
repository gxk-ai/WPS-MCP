"""
MCP Tool catalog for WPS operations.

Registers and manages all available MCP tools.
"""

import asyncio
import json
import logging
from typing import Dict, Any, List, Callable, Optional
from dataclasses import dataclass
from mcp.types import Tool

from ..config import Config
from ..session.manager import SessionManager
from ..skills.generator import SkillGenerator


logger = logging.getLogger(__name__)


@dataclass
class ToolHandler:
    """Handler for a MCP tool."""
    name: str
    description: str
    input_schema: Dict
    handler: Callable[[Dict], Any]


class ToolCatalog:
    """Catalog of MCP tools for WPS operations."""

    def __init__(
        self,
        session_manager: SessionManager,
        skill_generator: SkillGenerator,
        config: Config
    ):
        """Initialize tool catalog."""
        self.session_manager = session_manager
        self.skill_generator = skill_generator
        self.config = config
        self.tools: Dict[str, ToolHandler] = {}

        self._register_all_tools()

    def _register_all_tools(self) -> None:
        """Register all available tools."""
        # Environment and skill tools
        self._register_environment_tools()
        self._register_skill_tools()

        # Document tools
        self._register_document_tools()

        # Table tools
        self._register_table_tools()

        # Chart tools
        self._register_chart_tools()

        # Slide tools
        self._register_slide_tools()

        # Macro tools
        self._register_macro_tools()

        # Session tools
        self._register_session_tools()

        logger.info(f"Registered {len(self.tools)} tools")

    def list_tools(self) -> List[Tool]:
        """Return list of MCP Tool definitions."""
        return [
            Tool(
                name=tool.name,
                description=tool.description,
                inputSchema=tool.input_schema
            )
            for tool in self.tools.values()
        ]

    async def call(self, name: str, arguments: Dict) -> str:
        """Execute a tool and return result."""
        tool = self.tools.get(name)
        if not tool:
            raise ValueError(f"Unknown tool: {name}")

        # Record tool usage for Skill generation
        self.skill_generator.record_tool_usage(name)

        try:
            # Execute handler
            if asyncio.iscoroutinefunction(tool.handler):
                result = await tool.handler(arguments)
            else:
                result = tool.handler(arguments)

            return result

        except Exception as e:
            logger.error(f"Tool {name} execution failed: {e}")
            return json.dumps({
                "error": str(e),
                "tool": name
            }, indent=2)

    def _add_tool(self, tool: ToolHandler) -> None:
        """Add a tool to the catalog."""
        self.tools[tool.name] = tool

    # ============================================
    # Environment Tools
    # ============================================

    def _register_environment_tools(self) -> None:
        """Register environment detection tools."""
        from ..wpsenv.discovery import detect_wps_installation

        async def detect_wps_environment(args: Dict) -> str:
            """Detect WPS installation environment."""
            info = detect_wps_installation()
            result = {
                "tool": "detect_wps_environment",
                "wps_root": str(info.get("wps_root", "")),
                "version": info.get("version"),
                "components": info.get("components", []),
                "status": "ready" if info.get("wps_root") else "not_installed",
                "error": info.get("error")
            }
            return json.dumps(result, indent=2)

        self._add_tool(ToolHandler(
            name="detect_wps_environment",
            description="Detect WPS Office installation environment, including path, version, and available components",
            input_schema={
                "type": "object",
                "properties": {},
                "required": []
            },
            handler=detect_wps_environment
        ))

    # ============================================
    # Skill Tools
    # ============================================

    def _register_skill_tools(self) -> None:
        """Register skill management tools."""
        from ..skills.loader import SkillLoader

        skill_loader = SkillLoader(self.config.skill_dir)

        async def read_wps_skill(args: Dict) -> str:
            """Read a skill file."""
            skill_path = args.get("skill_path", "default")
            content, path = skill_loader.load(skill_path)
            return content

        async def generate_skill(args: Dict) -> str:
            """Generate a custom skill based on tool usage."""
            tools = args.get("tools", None)
            skill_path = self.skill_generator.generate_skill(tools)
            return f"Skill generated at: {skill_path}\n\nUse read_wps_skill to read the content."

        self._add_tool(ToolHandler(
            name="read_wps_skill",
            description="Read a WPS skill file and return its content for guidance",
            input_schema={
                "type": "object",
                "properties": {
                    "skill_path": {
                        "type": "string",
                        "description": "Path to skill file, or 'default' for the default skill"
                    }
                },
                "required": []
            },
            handler=read_wps_skill
        ))

        self._add_tool(ToolHandler(
            name="generate_skill",
            description="Generate a customized skill file based on the tools used in the current session",
            input_schema={
                "type": "object",
                "properties": {
                    "tools": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of tool names to include in the skill (optional)"
                    }
                },
                "required": []
            },
            handler=generate_skill
        ))

    # ============================================
    # Document Tools
    # ============================================

    def _register_document_tools(self) -> None:
        """Register document operation tools."""

        async def open_document(args: Dict) -> str:
            """Open an existing document."""
            file_path = args["file_path"]
            component = args.get("component")

            session = self.session_manager.open_document(file_path, component)
            return json.dumps({
                "tool": "open_document",
                "session_id": session.session_id,
                "component": session.component,
                "file_path": session.file_path
            }, indent=2)

        async def create_document(args: Dict) -> str:
            """Create a new document."""
            component = args.get("component", "wps")
            template = args.get("template")

            session = self.session_manager.create_document(component, template)
            return json.dumps({
                "tool": "create_document",
                "session_id": session.session_id,
                "component": session.component
            }, indent=2)

        async def read_document_content(args: Dict) -> str:
            """Read content from a document."""
            session_id = args["session_id"]
            range_spec = args.get("range")

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            content = session.read_content(range_spec)
            return json.dumps({
                "tool": "read_document_content",
                "session_id": session_id,
                "content": content
            }, indent=2)

        async def write_document_content(args: Dict) -> str:
            """Write content to a document."""
            session_id = args["session_id"]
            content = args["content"]
            position = args.get("position")

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            session.write_content(content, position)
            return json.dumps({
                "tool": "write_document_content",
                "session_id": session_id,
                "status": "success",
                "modified": session.modified
            }, indent=2)

        async def save_document(args: Dict) -> str:
            """Save a document."""
            session_id = args["session_id"]
            output_path = args.get("output_path")
            format = args.get("format")

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            session.save(output_path, format)
            return json.dumps({
                "tool": "save_document",
                "session_id": session_id,
                "saved_to": output_path or session.file_path
            }, indent=2)

        async def close_document(args: Dict) -> str:
            """Close a document."""
            session_id = args["session_id"]
            save = args.get("save", False)

            success = self.session_manager.close_session(session_id, save)
            return json.dumps({
                "tool": "close_document",
                "session_id": session_id,
                "status": "closed" if success else "not_found"
            }, indent=2)

        self._add_tool(ToolHandler(
            name="open_document",
            description="Open an existing document file (docx, xlsx, pptx, etc.)",
            input_schema={
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Path to the document file"},
                    "component": {"type": "string", "description": "Component type: wps, et, or wpp (auto-detected if omitted)"}
                },
                "required": ["file_path"]
            },
            handler=open_document
        ))

        self._add_tool(ToolHandler(
            name="create_document",
            description="Create a new empty document",
            input_schema={
                "type": "object",
                "properties": {
                    "component": {"type": "string", "description": "Component type: wps, et, or wpp", "default": "wps"},
                    "template": {"type": "string", "description": "Template file path (optional)"}
                },
                "required": []
            },
            handler=create_document
        ))

        self._add_tool(ToolHandler(
            name="read_document_content",
            description="Read content from an open document",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID of the document"},
                    "range": {"type": "object", "description": "Range specification (optional)"}
                },
                "required": ["session_id"]
            },
            handler=read_document_content
        ))

        self._add_tool(ToolHandler(
            name="write_document_content",
            description="Write content to an open document",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID of the document"},
                    "content": {"type": "string", "description": "Content to write"},
                    "position": {"type": "object", "description": "Position specification (optional)"}
                },
                "required": ["session_id", "content"]
            },
            handler=write_document_content
        ))

        self._add_tool(ToolHandler(
            name="save_document",
            description="Save an open document",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID of the document"},
                    "output_path": {"type": "string", "description": "Output file path (optional)"},
                    "format": {"type": "string", "description": "Output format: docx, pdf, xlsx, etc. (optional)"}
                },
                "required": ["session_id"]
            },
            handler=save_document
        ))

        self._add_tool(ToolHandler(
            name="close_document",
            description="Close an open document session",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID of the document"},
                    "save": {"type": "boolean", "description": "Save before closing", "default": False}
                },
                "required": ["session_id"]
            },
            handler=close_document
        ))

    # ============================================
    # Table Tools
    # ============================================

    def _register_table_tools(self) -> None:
        """Register table operation tools."""

        async def insert_table(args: Dict) -> str:
            """Insert a table into a document."""
            session_id = args["session_id"]
            rows = args.get("rows", 3)
            cols = args.get("cols", 3)

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            if session.component == "wps":
                # Insert table in Word document
                doc = session.document
                selection = doc.Application.Selection
                table = doc.Tables.Add(selection.Range, rows, cols)
                return json.dumps({
                    "tool": "insert_table",
                    "session_id": session_id,
                    "table_index": doc.Tables.Count,
                    "rows": rows,
                    "cols": cols
                }, indent=2)
            else:
                return json.dumps({"error": "insert_table is only for WPS (Word) documents"})

        async def read_table_data(args: Dict) -> str:
            """Read data from a table."""
            session_id = args["session_id"]
            table_index = args.get("table_index", 1)
            range_spec = args.get("range")

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            if session.component == "et":
                # Read from Excel sheet
                sheet_name = range_spec.get("sheet") if range_spec else None
                cells = range_spec.get("cells", "A1:Z100") if range_spec else "A1:Z100"

                wb = session.document
                sheet = wb.Worksheets(sheet_name) if sheet_name else wb.ActiveSheet
                values = sheet.Range(cells).Value

                # Convert to list format
                data = []
                if values:
                    if isinstance(values, (list, tuple)):
                        for row in values:
                            if isinstance(row, (list, tuple)):
                                data.append([str(v) if v else "" for v in row])
                            else:
                                data.append([str(values)])
                    else:
                        data = [[str(values)]]

                return json.dumps({
                    "tool": "read_table_data",
                    "session_id": session_id,
                    "data": data
                }, indent=2)

            elif session.component == "wps":
                # Read from Word table
                doc = session.document
                if table_index > doc.Tables.Count:
                    return json.dumps({"error": f"Table index {table_index} not found"})

                table = doc.Tables(table_index)
                data = []
                for row in table.Rows:
                    row_data = []
                    for cell in row.Cells:
                        row_data.append(cell.Range.Text.strip())
                    data.append(row_data)

                return json.dumps({
                    "tool": "read_table_data",
                    "session_id": session_id,
                    "data": data
                }, indent=2)

            return json.dumps({"error": "Unsupported component for table operations"})

        async def write_table_data(args: Dict) -> str:
            """Write data to a table."""
            session_id = args["session_id"]
            table_index = args.get("table_index", 1)
            data = args.get("data", [])
            range_spec = args.get("range")

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            if session.component == "et":
                # Write to Excel
                sheet_name = range_spec.get("sheet") if range_spec else None
                cells = range_spec.get("cells", "A1") if range_spec else "A1"

                wb = session.document
                sheet = wb.Worksheets(sheet_name) if sheet_name else wb.ActiveSheet
                sheet.Range(cells).Value = data

                session.modified = True
                return json.dumps({
                    "tool": "write_table_data",
                    "session_id": session_id,
                    "status": "success"
                }, indent=2)

            elif session.component == "wps":
                # Write to Word table
                doc = session.document
                if table_index > doc.Tables.Count:
                    return json.dumps({"error": f"Table index {table_index} not found"})

                table = doc.Tables(table_index)
                for i, row_data in enumerate(data):
                    if i < table.Rows.Count:
                        row = table.Rows(i + 1)
                        for j, cell_data in enumerate(row_data):
                            if j < row.Cells.Count:
                                row.Cells(j + 1).Range.Text = str(cell_data)

                session.modified = True
                return json.dumps({
                    "tool": "write_table_data",
                    "session_id": session_id,
                    "status": "success"
                }, indent=2)

            return json.dumps({"error": "Unsupported component for table operations"})

        self._add_tool(ToolHandler(
            name="insert_table",
            description="Insert a table into a WPS (Word) document",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID"},
                    "rows": {"type": "integer", "description": "Number of rows", "default": 3},
                    "cols": {"type": "integer", "description": "Number of columns", "default": 3}
                },
                "required": ["session_id"]
            },
            handler=insert_table
        ))

        self._add_tool(ToolHandler(
            name="read_table_data",
            description="Read data from a table in a document or spreadsheet",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID"},
                    "table_index": {"type": "integer", "description": "Table index for Word documents", "default": 1},
                    "range": {"type": "object", "description": "Range specification for Excel"}
                },
                "required": ["session_id"]
            },
            handler=read_table_data
        ))

        self._add_tool(ToolHandler(
            name="write_table_data",
            description="Write data to a table in a document or spreadsheet",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID"},
                    "table_index": {"type": "integer", "description": "Table index for Word documents", "default": 1},
                    "data": {"type": "array", "description": "2D array of data to write"},
                    "range": {"type": "object", "description": "Range specification for Excel"}
                },
                "required": ["session_id", "data"]
            },
            handler=write_table_data
        ))

    # ============================================
    # Chart Tools
    # ============================================

    def _register_chart_tools(self) -> None:
        """Register chart operation tools."""

        async def insert_chart(args: Dict) -> str:
            """Insert a chart into a document."""
            session_id = args["session_id"]
            chart_type = args.get("type", "column")
            data_range = args.get("data_range", {})

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            if session.component == "et":
                # Insert chart in Excel
                wb = session.document
                sheet_name = data_range.get("sheet")
                cells = data_range.get("cells", "A1:B10")

                sheet = wb.Worksheets(sheet_name) if sheet_name else wb.ActiveSheet

                chart = wb.Charts.Add()
                chart.ChartType = self._get_chart_type(chart_type)
                chart.SetSourceData(sheet.Range(cells))

                return json.dumps({
                    "tool": "insert_chart",
                    "session_id": session_id,
                    "chart_type": chart_type
                }, indent=2)

            return json.dumps({"error": "Charts are only supported in ET (Excel) documents"})

        self._add_tool(ToolHandler(
            name="insert_chart",
            description="Insert a chart into an Excel spreadsheet",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID"},
                    "type": {"type": "string", "description": "Chart type: column, line, pie, bar, scatter", "default": "column"},
                    "data_range": {"type": "object", "description": "Data range specification"}
                },
                "required": ["session_id"]
            },
            handler=insert_chart
        ))

    def _get_chart_type(self, chart_type: str) -> int:
        """Convert chart type string to Excel constant."""
        chart_types = {
            "column": 51,  # xlColumnClustered
            "line": 4,     # xlLine
            "pie": 5,      # xlPie
            "bar": 57,     # xlBarClustered
            "scatter": 72, # xlXYScatter
            "area": 1,     # xlArea
        }
        return chart_types.get(chart_type, 51)

    # ============================================
    # Slide Tools
    # ============================================

    def _register_slide_tools(self) -> None:
        """Register slide operation tools."""

        async def insert_slide(args: Dict) -> str:
            """Insert a slide into a presentation."""
            session_id = args["session_id"]
            layout = args.get("layout", "blank")
            position = args.get("position")

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            if session.component != "wpp":
                return json.dumps({"error": "Slides are only supported in WPP (PowerPoint) documents"})

            pres = session.document

            if position:
                slide = pres.Slides.Add(position, self._get_slide_layout(layout))
            else:
                slide_count = pres.Slides.Count
                slide = pres.Slides.Add(slide_count + 1, self._get_slide_layout(layout))

            session.modified = True
            return json.dumps({
                "tool": "insert_slide",
                "session_id": session_id,
                "slide_index": pres.Slides.Count
            }, indent=2)

        async def read_slide_content(args: Dict) -> str:
            """Read content from a slide."""
            session_id = args["session_id"]
            slide_index = args.get("slide_index", 1)

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            if session.component != "wpp":
                return json.dumps({"error": "Slides are only supported in WPP documents"})

            pres = session.document
            if slide_index > pres.Slides.Count:
                return json.dumps({"error": f"Slide {slide_index} not found"})

            slide = pres.Slides(slide_index)
            content_parts = []

            for shape in slide.Shapes:
                shape_info = {
                    "type": shape.Type,
                    "has_text": False,
                    "text": ""
                }
                if shape.HasTextFrame:
                    if shape.TextFrame.HasText:
                        shape_info["has_text"] = True
                        shape_info["text"] = shape.TextFrame.TextRange.Text
                content_parts.append(shape_info)

            return json.dumps({
                "tool": "read_slide_content",
                "session_id": session_id,
                "slide_index": slide_index,
                "shapes": content_parts
            }, indent=2)

        async def write_slide_content(args: Dict) -> str:
            """Write content to a slide."""
            session_id = args["session_id"]
            slide_index = args.get("slide_index", 1)
            content = args.get("content", {})

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            if session.component != "wpp":
                return json.dumps({"error": "Slides are only supported in WPP documents"})

            pres = session.document
            if slide_index > pres.Slides.Count:
                return json.dumps({"error": f"Slide {slide_index} not found"})

            slide = pres.Slides(slide_index)

            # Write text content
            if "text" in content:
                for shape in slide.Shapes:
                    if shape.HasTextFrame:
                        shape.TextFrame.TextRange.Text = content["text"]
                        break

            # Add new text box
            if "add_text" in content:
                text = content["add_text"]
                left = content.get("left", 100)
                top = content.get("top", 100)
                width = content.get("width", 400)
                height = content.get("height", 100)

                shape = slide.Shapes.AddTextbox(1, left, top, width, height)
                shape.TextFrame.TextRange.Text = text

            session.modified = True
            return json.dumps({
                "tool": "write_slide_content",
                "session_id": session_id,
                "status": "success"
            }, indent=2)

        self._add_tool(ToolHandler(
            name="insert_slide",
            description="Insert a new slide into a presentation",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID"},
                    "layout": {"type": "string", "description": "Slide layout: blank, title, content", "default": "blank"},
                    "position": {"type": "integer", "description": "Position to insert slide (optional)"}
                },
                "required": ["session_id"]
            },
            handler=insert_slide
        ))

        self._add_tool(ToolHandler(
            name="read_slide_content",
            description="Read content from a slide",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID"},
                    "slide_index": {"type": "integer", "description": "Slide index", "default": 1}
                },
                "required": ["session_id"]
            },
            handler=read_slide_content
        ))

        self._add_tool(ToolHandler(
            name="write_slide_content",
            description="Write content to a slide",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID"},
                    "slide_index": {"type": "integer", "description": "Slide index", "default": 1},
                    "content": {"type": "object", "description": "Content to write"}
                },
                "required": ["session_id"]
            },
            handler=write_slide_content
        ))

    def _get_slide_layout(self, layout: str) -> int:
        """Convert layout string to PowerPoint constant."""
        layouts = {
            "blank": 12,        # ppLayoutBlank
            "title": 1,         # ppLayoutTitle
            "content": 1,       # ppLayoutTitle
            "two_content": 3,   # ppLayoutTwoColumnText
        }
        return layouts.get(layout, 12)

    # ============================================
    # Macro Tools
    # ============================================

    def _register_macro_tools(self) -> None:
        """Register macro execution tools."""

        async def execute_macro(args: Dict) -> str:
            """Execute a VBA macro."""
            session_id = args["session_id"]
            code = args.get("code", "")

            session = self.session_manager.get_session(session_id)
            if not session:
                return json.dumps({"error": f"Session not found: {session_id}"})

            result = session.execute_macro(code)
            return json.dumps({
                "tool": "execute_macro",
                "session_id": session_id,
                "result": result
            }, indent=2)

        self._add_tool(ToolHandler(
            name="execute_macro",
            description="Execute a VBA macro in a document",
            input_schema={
                "type": "object",
                "properties": {
                    "session_id": {"type": "string", "description": "Session ID"},
                    "code": {"type": "string", "description": "VBA macro code or macro name"}
                },
                "required": ["session_id", "code"]
            },
            handler=execute_macro
        ))

    # ============================================
    # Session Tools
    # ============================================

    def _register_session_tools(self) -> None:
        """Register session management tools."""

        async def list_sessions(args: Dict) -> str:
            """List all active sessions."""
            sessions = self.session_manager.list_sessions()
            return json.dumps({
                "tool": "list_sessions",
                "sessions": sessions,
                "count": len(sessions)
            }, indent=2)

        self._add_tool(ToolHandler(
            name="list_sessions",
            description="List all active document sessions",
            input_schema={
                "type": "object",
                "properties": {},
                "required": []
            },
            handler=list_sessions
        ))