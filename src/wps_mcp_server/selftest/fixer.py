"""
Auto-fixer for common WPS MCP Server issues.

Provides automatic diagnosis and correction strategies.
"""

import os
import sys
import subprocess
import logging
from typing import Dict, Callable, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class AutoFixer:
    """Auto-fixer for common issues."""

    FIX_STRATEGIES: Dict[str, Callable] = {}

    def __init__(self):
        """Initialize auto-fixer."""
        self._register_strategies()

    def _register_strategies(self) -> None:
        """Register fix strategies."""
        self.FIX_STRATEGIES = {
            "missing_file": self._fix_missing_file,
            "missing_import": self._fix_missing_import,
            "syntax_error": self._fix_syntax_error,
            "com_error": self._fix_com_error,
            "permission_error": self._fix_permission_error,
            "pip_install_failed": self._fix_pip_install,
        }

    def diagnose(self, error: Exception) -> str:
        """Diagnose error type."""
        error_map = {
            FileNotFoundError: "missing_file",
            ImportError: "missing_import",
            ModuleNotFoundError: "missing_import",
            SyntaxError: "syntax_error",
            PermissionError: "permission_error",
        }

        # Check for COM error
        try:
            import pywintypes
            if isinstance(error, pywintypes.com_error):
                return "com_error"
        except ImportError:
            pass

        # Check for pip install error
        if "pip" in str(error).lower() or "install" in str(error).lower():
            return "pip_install_failed"

        return error_map.get(type(error), "unknown")

    def fix(self, error_type: str, context: Dict) -> bool:
        """Execute fix strategy."""
        strategy = self.FIX_STRATEGIES.get(error_type)

        if strategy:
            try:
                result = strategy(**context)
                logger.info(f"Fix strategy {error_type} executed: {result}")
                return result
            except Exception as e:
                logger.error(f"Fix strategy failed: {e}")
                return False

        logger.warning(f"No fix strategy for {error_type}")
        return False

    def _fix_missing_file(self, path: str = "", content: str = "") -> bool:
        """Fix missing file by creating it."""
        if not path:
            return False

        try:
            file_path = Path(path)

            # Create parent directories
            file_path.parent.mkdir(parents=True, exist_ok=True)

            # Write content or create empty file
            if content:
                file_path.write_text(content, encoding="utf-8")
            else:
                file_path.touch()

            logger.info(f"Created file: {path}")
            return True

        except Exception as e:
            logger.error(f"Failed to create file: {e}")
            return False

    def _fix_missing_import(self, package: str = "") -> bool:
        """Fix missing import by installing package."""
        if not package:
            return False

        try:
            # Try standard pip install
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package],
                capture_output=True,
                timeout=60,
            )

            if result.returncode == 0:
                logger.info(f"Installed package: {package}")
                return True

            # Try alternative index
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package,
                 "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"],
                capture_output=True,
                timeout=60,
            )

            return result.returncode == 0

        except Exception as e:
            logger.error(f"Failed to install package: {e}")
            return False

    def _fix_syntax_error(self, code: str = "", file_path: str = "") -> bool:
        """Fix syntax error in code."""
        if not code and file_path:
            try:
                code = Path(file_path).read_text(encoding="utf-8")
            except Exception:
                return False

        # Common syntax fixes
        fixes = [
            ("'''", '"""'),  # Quote standardization
            ("print ", "print("),  # Python 3 print
            ("except ,", "except as"),  # except syntax
            (":\n    pass", ": ..."),  # Empty block
        ]

        for old, new in fixes:
            code = code.replace(old, new)

        if file_path:
            try:
                Path(file_path).write_text(code, encoding="utf-8")
                return True
            except Exception:
                return False

        return True

    def _fix_com_error(self) -> bool:
        """Fix COM error by resetting COM environment."""
        try:
            import pythoncom

            # Uninitialize
            try:
                pythoncom.CoUninitialize()
            except Exception:
                pass

            # Reinitialize
            pythoncom.CoInitialize()

            logger.info("COM environment reset")
            return True

        except ImportError:
            logger.warning("pythoncom not available")
            return False

    def _fix_permission_error(self, path: str = "") -> bool:
        """Fix permission error."""
        if not path:
            return False

        try:
            import stat

            # Add write permission
            os.chmod(path, stat.S_IWRITE | stat.S_IREAD)

            logger.info(f"Fixed permissions for: {path}")
            return True

        except Exception as e:
            logger.error(f"Failed to fix permissions: {e}")
            return False

    def _fix_pip_install(self, package: str = "wps-mcp-server") -> bool:
        """Fix pip install failure."""
        try:
            # Try reinstall
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "-e", ".", "--force-reinstall"],
                capture_output=True,
                timeout=120,
            )

            if result.returncode == 0:
                return True

            # Try with alternative index
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "-e", ".",
                 "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"],
                capture_output=True,
                timeout=120,
            )

            return result.returncode == 0

        except Exception as e:
            logger.error(f"Failed pip install: {e}")
            return False


def diagnose_and_fix(error: Exception, context: Dict = None) -> bool:
    """Convenience function to diagnose and fix an error."""
    fixer = AutoFixer()
    error_type = fixer.diagnose(error)
    return fixer.fix(error_type, context or {})