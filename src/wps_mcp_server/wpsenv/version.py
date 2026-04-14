"""
WPS version detection utilities.
"""

from pathlib import Path
from typing import Optional, Dict
import re


def parse_version_string(version_str: str) -> Dict:
    """Parse version string into structured format."""
    result = {
        "full": version_str,
        "major": None,
        "minor": None,
        "patch": None,
        "year": None
    }

    # Try to extract year (like 2026)
    year_match = re.search(r"(\d{4})", version_str)
    if year_match:
        result["year"] = int(year_match.group(1))

    # Try to extract semantic version (like 12.1.0)
    semver_match = re.search(r"(\d+)\.(\d+)\.(\d+)", version_str)
    if semver_match:
        result["major"] = int(semver_match.group(1))
        result["minor"] = int(semver_match.group(2))
        result["patch"] = int(semver_match.group(3))

    return result


def get_version_from_file(wps_root: Path) -> Optional[str]:
    """Read version from version file."""
    version_files = [
        wps_root / "version.txt",
        wps_root / "versionInfo",
        wps_root / "VERSION",
    ]

    for vf in version_files:
        if vf.exists():
            try:
                content = vf.read_text(encoding="utf-8", errors="ignore")
                for line in content.splitlines():
                    line = line.strip()
                    if line and any(c.isdigit() for c in line):
                        return line
            except Exception:
                pass

    return None


def compare_versions(v1: str, v2: str) -> int:
    """Compare two version strings. Returns -1, 0, or 1."""
    parsed1 = parse_version_string(v1)
    parsed2 = parse_version_string(v2)

    # Compare by year if available
    if parsed1["year"] and parsed2["year"]:
        if parsed1["year"] < parsed2["year"]:
            return -1
        elif parsed1["year"] > parsed2["year"]:
            return 1

    # Compare by semantic version
    if parsed1["major"] and parsed2["major"]:
        for key in ["major", "minor", "patch"]:
            if parsed1[key] < parsed2[key]:
                return -1
            elif parsed1[key] > parsed2[key]:
                return 1

    return 0