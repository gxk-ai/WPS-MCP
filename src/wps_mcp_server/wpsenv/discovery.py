"""
WPS environment detection module.

Detects WPS Office installation path and version information.
"""

import os
import winreg
from pathlib import Path
from typing import Dict, List, Optional
import logging
import re


logger = logging.getLogger(__name__)


# Standard WPS installation paths (system-level)
SYSTEM_PATHS = [
    Path("C:/Program Files/Kingsoft/WPS Office"),
    Path("C:/Program Files (x86)/Kingsoft/WPS Office"),
    Path("C:/Program Files (x86)/Kingsoft/WPSOffice"),
    Path("D:/Program Files/Kingsoft/WPS Office"),
    Path("D:/WPS Office"),
]

# User-level installation paths (AppData)
def _get_user_paths() -> List[Path]:
    """Get user-level WPS installation paths."""
    local_app_data = os.environ.get("LOCALAPPDATA", "")
    if local_app_data:
        user_root = Path(local_app_data) / "Kingsoft" / "WPS Office"
        if user_root.exists():
            # Find version directories
            version_dirs = list(user_root.glob("*"))
            return [v / "office6" for v in version_dirs if v.is_dir() and (v / "office6").exists()]
    return []


# Registry keys to check
REGISTRY_KEYS = [
    (winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\Kingsoft\\WPS"),
    (winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\WOW6432Node\\Kingsoft\\WPS"),
    (winreg.HKEY_CURRENT_USER, "SOFTWARE\\Kingsoft\\WPS"),
]


def detect_wps_installation() -> Dict:
    """
    Detect WPS Office installation.

    Returns:
        Dict containing:
            - wps_root: Path to WPS installation (office6 directory)
            - version: Version string
            - components: List of available components
            - error: Error message if detection failed
    """
    result = {
        "wps_root": None,
        "version": None,
        "components": [],
        "error": None
    }

    # 1. Try registry first
    for hkey, subkey in REGISTRY_KEYS:
        try:
            key = winreg.OpenKey(hkey, subkey)
            path, _ = winreg.QueryValueEx(key, "InstallPath")
            if path:
                wps_root = Path(path)
                # Handle different directory structures
                office6 = wps_root / "office6"
                if office6.exists():
                    wps_root = office6
                result["wps_root"] = wps_root
                result["version"] = _detect_version(wps_root)
                result["components"] = _detect_components(wps_root)
                winreg.CloseKey(key)
                logger.info(f"WPS detected via registry: {result}")
                return result
        except WindowsError:
            continue

    # 2. Try user-level installation (AppData\Local)
    user_paths = _get_user_paths()
    for path in user_paths:
        if _has_executables(path):
            result["wps_root"] = path
            result["version"] = _detect_version(path)
            result["components"] = _detect_components(path)
            logger.info(f"WPS detected via user path: {result}")
            return result

    # 3. Try system-level standard paths
    for path in SYSTEM_PATHS:
        if path.exists():
            # Check for office6 subdirectory
            office6 = path / "office6"
            if office6.exists() and _has_executables(office6):
                result["wps_root"] = office6
                result["version"] = _detect_version(office6)
                result["components"] = _detect_components(office6)
                logger.info(f"WPS detected via system path: {result}")
                return result
            elif _has_executables(path):
                result["wps_root"] = path
                result["version"] = _detect_version(path)
                result["components"] = _detect_components(path)
                logger.info(f"WPS detected via system path: {result}")
                return result

    # Not found
    result["error"] = "WPS Office installation not found"
    logger.warning(result["error"])
    return result


def _has_executables(path: Path) -> bool:
    """Check if path contains WPS executables."""
    return (path / "wps.exe").exists() or (path / "et.exe").exists() or (path / "wpp.exe").exists()


def _detect_version(wps_root: Path) -> str:
    """Detect WPS version from installation directory."""
    # Method 1: Look for version file
    version_patterns = [
        wps_root / "version.txt",
        wps_root / "versionInfo",
        wps_root.parent / "version.txt",  # Parent directory for user installs
    ]

    for pattern in version_patterns:
        if isinstance(pattern, Path) and pattern.exists():
            try:
                content = pattern.read_text(encoding="utf-8", errors="ignore")
                for line in content.splitlines():
                    if "version" in line.lower() or re.search(r'\d+\.\d+', line):
                        return line.strip()
            except Exception:
                pass

    # Method 2: Extract version from directory path
    # User install: .../WPS Office/12.1.0.25225/office6
    for part in wps_root.parts:
        match = re.search(r'^\d+\.\d+\.\d+\.\d+$', part)
        if match:
            return part
        # Also try shorter versions
        match = re.search(r'^\d+\.\d+', part)
        if match:
            return part

    # Method 3: Try to get from parent directory name
    parent = wps_root.parent
    if parent.name and re.search(r'\d+', parent.name):
        return parent.name

    return "Unknown"


def _detect_components(wps_root: Path) -> List[str]:
    """Detect available WPS components."""
    components = []

    exe_map = {
        "wps": "wps.exe",
        "et": "et.exe",
        "wpp": "wpp.exe"
    }

    for component, exe in exe_map.items():
        exe_path = wps_root / exe
        if exe_path.exists():
            components.append(component)

    return components


def get_component_exe(component: str, wps_root: Path) -> Optional[Path]:
    """Get the executable path for a component."""
    exe_map = {
        "wps": "wps.exe",
        "et": "et.exe",
        "wpp": "wpp.exe"
    }

    exe = exe_map.get(component)
    if not exe:
        return None

    exe_path = wps_root / exe
    if exe_path.exists():
        return exe_path

    return None


def get_component_progid(component: str) -> str:
    """Get COM ProgID for a component."""
    progid_map = {
        "wps": "KWps.Application",
        "et": "Ket.Application",
        "wpp": "KWpp.Application"
    }
    return progid_map.get(component, "KWps.Application")