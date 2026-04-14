"""
WPS environment detection module.
"""

from .discovery import detect_wps_installation, get_component_exe, get_component_progid
from .version import parse_version_string, get_version_from_file, compare_versions


__all__ = [
    "detect_wps_installation",
    "get_component_exe",
    "get_component_progid",
    "parse_version_string",
    "get_version_from_file",
    "compare_versions",
]