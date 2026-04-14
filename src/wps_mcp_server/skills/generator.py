"""
Skill generator for WPS MCP Server.

Generates customized skill files based on tool usage patterns.
"""

from pathlib import Path
from typing import Set, Optional, List, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class SkillGenerator:
    """Generator for customized WPS skills."""

    TOOL_TO_TEMPLATE: Dict[str, str] = {
        # Document tools
        "open_document": "document_skill.md",
        "create_document": "document_skill.md",
        "read_document_content": "document_skill.md",
        "write_document_content": "document_skill.md",
        "save_document": "document_skill.md",
        "close_document": "document_skill.md",
        "execute_macro": "document_skill.md",

        # Table tools
        "insert_table": "table_skill.md",
        "read_table_data": "table_skill.md",
        "write_table_data": "table_skill.md",

        # Chart tools
        "insert_chart": "table_skill.md",

        # Slide tools
        "insert_slide": "slide_skill.md",
        "read_slide_content": "slide_skill.md",
        "write_slide_content": "slide_skill.md",

        # Environment tools
        "detect_wps_environment": "base_skill.md",
        "read_wps_skill": "base_skill.md",
        "generate_skill": "base_skill.md",
        "list_sessions": "base_skill.md",
    }

    def __init__(self, skill_dir: Optional[Path] = None):
        """Initialize skill generator."""
        if skill_dir is None:
            skill_dir = Path.home() / ".claude" / "wps-skills"

        self.skill_dir = Path(skill_dir)
        self.templates_dir = Path(__file__).parent / "templates"

        self.used_tools: Set[str] = set()
        self.usage_log: List[Dict] = []

    def record_tool_usage(self, tool_name: str) -> None:
        """Record that a tool was used."""
        self.used_tools.add(tool_name)
        self.usage_log.append({
            "tool": tool_name,
            "timestamp": datetime.now().isoformat(),
        })
        logger.debug(f"Recorded tool usage: {tool_name}")

    def generate_skill(self, tools: Optional[List[str]] = None) -> str:
        """
        Generate a customized skill file.

        Args:
            tools: Optional list of tool names to include
                   (defaults to all used tools)

        Returns:
            Path to generated skill file
        """
        # Determine which tools to include
        target_tools = set(tools) if tools else self.used_tools

        # Get relevant templates
        relevant_templates: Set[str] = set()
        for tool in target_tools:
            template = self.TOOL_TO_TEMPLATE.get(tool)
            if template:
                relevant_templates.add(template)

        # If no templates found, use base_skill
        if not relevant_templates:
            relevant_templates.add("base_skill.md")

        # Build skill content
        fragments = [self._load_template("base_skill.md")]

        for template in sorted(relevant_templates):
            if template != "base_skill.md":
                fragment = self._load_template(template)
                if fragment:
                    fragments.append(fragment)

        # Add usage section
        if self.usage_log:
            fragments.append(self._build_usage_section())

        # Add tool list section
        fragments.append(self._build_tool_section(target_tools))

        # Create skill directory
        self.skill_dir.mkdir(parents=True, exist_ok=True)

        # Generate skill file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        skill_path = self.skill_dir / f"dynamic_skill_{timestamp}.md"

        content = "\n\n---\n\n".join(fragments)
        skill_path.write_text(content, encoding="utf-8")

        logger.info(f"Generated skill at {skill_path}")
        return str(skill_path)

    def _load_template(self, template_name: str) -> str:
        """Load template content."""
        template_path = self.templates_dir / template_name
        if template_path.exists():
            return template_path.read_text(encoding="utf-8")
        return f"# {template_name}\n\n(Template not found)\n"

    def _build_usage_section(self) -> str:
        """Build usage log section."""
        lines = [
            "# 工具使用记录",
            "",
            "以下是本次会话中使用过的工具：",
            "",
        ]

        for entry in self.usage_log[-20:]:  # 最近 20 次
            lines.append(f"- `{entry['tool']}` at {entry['timestamp']}")

        return "\n".join(lines)

    def _build_tool_section(self, tools: Set[str]) -> str:
        """Build tool list section."""
        lines = [
            "# 使用的工具列表",
            "",
            "本次 Skill 包含以下工具的使用指导：",
            "",
        ]

        for tool in sorted(tools):
            template = self.TOOL_TO_TEMPLATE.get(tool, "base_skill.md")
            lines.append(f"- `{tool}` (参考: {template})")

        return "\n".join(lines)

    def clear_usage(self) -> None:
        """Clear usage records."""
        self.used_tools.clear()
        self.usage_log.clear()

    def get_usage_stats(self) -> Dict:
        """Get usage statistics."""
        return {
            "total_tools": len(self.used_tools),
            "total_calls": len(self.usage_log),
            "tools": sorted(self.used_tools),
            "last_usage": self.usage_log[-1] if self.usage_log else None,
        }