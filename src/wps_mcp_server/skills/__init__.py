"""
Skills module for WPS MCP Server.

Provides skill loading and generation functionality.
"""

from pathlib import Path
from typing import Optional

from .loader import SkillLoader
from .generator import SkillGenerator


__all__ = [
    "SkillLoader",
    "SkillGenerator",
]


# Convenience function to get default skill path
def get_default_skill_path(wps_root: Optional[Path] = None) -> Path:
    """Get the default skill file path."""
    if wps_root:
        return wps_root / "Tools" / "wps-skills" / "SKILL.md"
    return Path.home() / ".claude" / "wps-skills" / "SKILL.md"