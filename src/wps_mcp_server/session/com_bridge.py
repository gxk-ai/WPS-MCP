"""
COM interface bridge for WPS Office.

Provides COM object creation and management for WPS components.
"""

import logging
import pythoncom
import win32com.client
from typing import Optional, Any, Dict

logger = logging.getLogger(__name__)


class WpsCOMBridge:
    """Bridge to WPS COM objects."""

    COMPONENTS = {
        "wps": "KWps.Application",   # WPS 文字
        "et": "Ket.Application",      # WPS 表格
        "wpp": "KWpp.Application",    # WPS 演示
    }

    DOCUMENT_METHODS = {
        "wps": {"open": "Documents.Open", "create": "Documents.Add"},
        "et": {"open": "Workbooks.Open", "create": "Workbooks.Add"},
        "wpp": {"open": "Presentations.Open", "create": "Presentations.Add"},
    }

    def __init__(self, component: str, visible: bool = False):
        """Initialize COM bridge for specified component."""
        self.component = component
        self.visible = visible
        self.app: Optional[Any] = None
        self._initialized = False

        self._initialize_com()

    def _initialize_com(self) -> None:
        """Initialize COM environment and create application object."""
        try:
            # Initialize COM
            pythoncom.CoInitialize()

            # Get ProgID
            progid = self.COMPONENTS.get(self.component)
            if not progid:
                raise ValueError(f"Unknown component: {self.component}")

            # Create COM object
            self.app = win32com.client.Dispatch(progid)
            self.app.Visible = self.visible
            self._initialized = True

            logger.info(f"COM bridge initialized for {self.component}")

        except Exception as e:
            logger.error(f"Failed to initialize COM for {self.component}: {e}")
            self._initialized = False
            raise

    def open_document(self, path: str) -> Any:
        """Open an existing document."""
        if not self._initialized:
            raise RuntimeError("COM bridge not initialized")

        methods = self.DOCUMENT_METHODS[self.component]
        open_method = methods["open"]

        # Split method path and execute
        parts = open_method.split(".")
        obj = self.app
        for part in parts[:-1]:
            obj = getattr(obj, part)

        logger.info(f"Opening document: {path}")
        return getattr(obj, parts[-1])(path)

    def create_document(self) -> Any:
        """Create a new document."""
        if not self._initialized:
            raise RuntimeError("COM bridge not initialized")

        methods = self.DOCUMENT_METHODS[self.component]
        create_method = methods["create"]

        # Split method path and execute
        parts = create_method.split(".")
        obj = self.app
        for part in parts[:-1]:
            obj = getattr(obj, part)

        logger.info(f"Creating new document for {self.component}")
        return getattr(obj, parts[-1])()

    def close_document(self, doc: Any, save: bool = False) -> None:
        """Close a document."""
        try:
            doc.Close(SaveChanges=save)
            logger.info(f"Document closed (save={save})")
        except Exception as e:
            logger.warning(f"Error closing document: {e}")

    def save_document(self, doc: Any, path: Optional[str] = None, format: Optional[str] = None) -> None:
        """Save document to specified path."""
        try:
            if path:
                if format:
                    # Map format to WPS format codes
                    format_map = self._get_format_map()
                    format_code = format_map.get(format, 16)  # Default to docx
                    doc.SaveAs(path, FileFormat=format_code)
                else:
                    doc.SaveAs(path)
                logger.info(f"Document saved to {path}")
            else:
                doc.Save()
                logger.info("Document saved")
        except Exception as e:
            logger.error(f"Error saving document: {e}")
            raise

    def _get_format_map(self) -> Dict[str, int]:
        """Get file format codes for WPS."""
        if self.component == "wps":
            return {
                "docx": 16,
                "doc": 0,
                "pdf": 17,
                "txt": 7,
                "html": 8,
                "rtf": 6,
            }
        elif self.component == "et":
            return {
                "xlsx": 51,
                "xls": 43,
                "csv": 6,
                "pdf": 57,
            }
        elif self.component == "wpp":
            return {
                "pptx": 24,
                "ppt": 1,
                "pdf": 32,
            }
        return {}

    def quit(self) -> None:
        """Quit the application."""
        try:
            if self.app:
                self.app.Quit()
                logger.info(f"{self.component} application quit")
        except Exception as e:
            logger.warning(f"Error quitting application: {e}")

        # Uninitialize COM
        try:
            pythoncom.CoUninitialize()
        except Exception:
            pass

        self._initialized = False
        self.app = None

    def is_initialized(self) -> bool:
        """Check if COM bridge is initialized."""
        return self._initialized

    def get_active_document(self) -> Optional[Any]:
        """Get the active document."""
        if not self._initialized:
            return None

        try:
            if self.component == "wps":
                return self.app.ActiveDocument
            elif self.component == "et":
                return self.app.ActiveWorkbook
            elif self.component == "wpp":
                return self.app.ActivePresentation
        except Exception:
            return None

    def run_macro(self, doc: Any, code: str) -> Any:
        """Execute VBA macro code."""
        if not self._initialized:
            raise RuntimeError("COM bridge not initialized")

        try:
            # Run macro through application
            result = self.app.Run(code)
            logger.info(f"Macro executed: {code}")
            return result
        except Exception as e:
            logger.error(f"Macro execution failed: {e}")
            raise