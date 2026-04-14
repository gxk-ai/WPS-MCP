"""
Configuration management for WPS MCP Server.

Handles CLI argument parsing, environment variables, and config validation.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
import argparse
import os
import logging


@dataclass
class Config:
    """WPS MCP Server configuration."""

    wps_root: Path
    display_mode: str = "visible"  # "visible" or "hidden"
    skill_dir: Optional[Path] = None
    auto_skill: bool = True
    log_level: str = "info"
    initial_working_folder: Optional[Path] = None

    def __post_init__(self):
        """Validate and set defaults after initialization."""
        self.wps_root = Path(self.wps_root)

        # Set skill_dir based on wps_root if not specified
        if self.skill_dir is None:
            self.skill_dir = self.wps_root / "Tools" / "wps-skills"
        else:
            self.skill_dir = Path(self.skill_dir)

        # Set initial working folder
        if self.initial_working_folder is None:
            self.initial_working_folder = Path.cwd()
        else:
            self.initial_working_folder = Path(self.initial_working_folder)

        # Setup logging
        self._setup_logging()

    def _setup_logging(self):
        """Configure logging based on log_level."""
        level = getattr(logging, self.log_level.upper(), logging.INFO)
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    def validate(self) -> bool:
        """Validate configuration values."""
        # Validate display_mode
        if self.display_mode not in ("visible", "hidden"):
            raise ValueError(f"Invalid display_mode: {self.display_mode}")

        # Validate log_level
        valid_levels = ("debug", "info", "warning", "error")
        if self.log_level.lower() not in valid_levels:
            raise ValueError(f"Invalid log_level: {self.log_level}")

        # Create skill_dir if needed
        if self.auto_skill and self.skill_dir:
            self.skill_dir.mkdir(parents=True, exist_ok=True)

        return True


def parse_args(args: Optional[list] = None) -> Config:
    """Parse command line arguments and return Config."""
    parser = argparse.ArgumentParser(
        prog="wps-mcp-server",
        description="MCP Server for WPS Office automation"
    )

    parser.add_argument(
        "--wps-root",
        type=str,
        default=None,
        help="WPS Office installation root directory"
    )

    parser.add_argument(
        "--display-mode",
        type=str,
        choices=["visible", "hidden"],
        default="visible",
        help="WPS window visibility mode"
    )

    parser.add_argument(
        "--skill-dir",
        type=str,
        default=None,
        help="Directory for Skill files"
    )

    parser.add_argument(
        "--auto-skill",
        type=bool,
        default=True,
        help="Enable automatic Skill generation"
    )

    parser.add_argument(
        "--log-level",
        type=str,
        choices=["debug", "info", "warning", "error"],
        default="info",
        help="Logging level"
    )

    parser.add_argument(
        "--initial-working-folder",
        type=str,
        default=None,
        help="Initial working folder for document operations"
    )

    parsed = parser.parse_args(args)

    # Auto-detect WPS root if not specified
    wps_root = parsed.wps_root
    if wps_root is None:
        from .wpsenv.discovery import detect_wps_installation
        info = detect_wps_installation()
        if info.get("wps_root"):
            wps_root = str(info["wps_root"])
        else:
            # Default path
            wps_root = "C:\\Program Files\\Kingsoft\\WPS Office"

    config = Config(
        wps_root=Path(wps_root),
        display_mode=parsed.display_mode,
        skill_dir=Path(parsed.skill_dir) if parsed.skill_dir else None,
        auto_skill=parsed.auto_skill,
        log_level=parsed.log_level,
        initial_working_folder=Path(parsed.initial_working_folder) if parsed.initial_working_folder else None
    )

    config.validate()
    return config