"""
Skill file loader for WPS MCP Server.

Loads skill files and returns their content.
"""

from pathlib import Path
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class SkillLoader:
    """Loader for WPS skill files."""

    def __init__(self, skill_dir: Optional[Path] = None):
        """Initialize skill loader."""
        if skill_dir is None:
            skill_dir = Path.home() / ".claude" / "wps-skills"

        self.skill_dir = Path(skill_dir)
        self.templates_dir = Path(__file__).parent / "templates"
        self.default_skill = self.skill_dir / "SKILL.md"

    def load(self, skill_path: Optional[str] = None) -> Tuple[str, str]:
        """
        Load a skill file and return content and path.

        Args:
            skill_path: Path to skill file, or 'default' for default skill

        Returns:
            Tuple of (content, path)
        """
        if skill_path is None or skill_path == "default":
            path = self.default_skill

            # Create default skill if not exists
            if not path.exists():
                self._create_default_skill()
        else:
            path = Path(skill_path)

            if not path.exists():
                logger.warning(f"Skill file not found: {path}")
                return f"Skill file not found: {skill_path}", str(path)

        try:
            content = path.read_text(encoding="utf-8")
            logger.info(f"Loaded skill from {path}")
            return content, str(path)
        except Exception as e:
            logger.error(f"Error reading skill file: {e}")
            return f"Error reading skill file: {str(e)}", str(path)

    def _create_default_skill(self) -> None:
        """Create default skill file by merging templates."""
        self.skill_dir.mkdir(parents=True, exist_ok=True)

        content = self._merge_templates()
        self.default_skill.write_text(content, encoding="utf-8")

        logger.info(f"Created default skill at {self.default_skill}")

    def _merge_templates(self) -> str:
        """Merge all templates into default skill."""
        fragments = []

        # Load templates in order
        template_order = [
            "base_skill.md",
            "document_skill.md",
            "table_skill.md",
            "slide_skill.md",
        ]

        for template_name in template_order:
            template_path = self.templates_dir / template_name
            if template_path.exists():
                fragment = template_path.read_text(encoding="utf-8")
                fragments.append(fragment)
            else:
                fragments.append(f"\n# {template_name}\n\n(Template not found)\n")

        return "\n\n---\n\n".join(fragments)

    def list_templates(self) -> list:
        """List available skill templates."""
        return list(self.templates_dir.glob("*.md"))

    def get_template(self, template_name: str) -> Optional[str]:
        """Get content of a specific template."""
        template_path = self.templates_dir / template_name
        if template_path.exists():
            return template_path.read_text(encoding="utf-8")
        return None