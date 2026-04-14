"""
Session manager for WPS documents.

Manages multiple WPS components and document sessions.
"""

import uuid
import logging
from typing import Dict, Optional, List, Any
from pathlib import Path

from ..config import Config
from .com_bridge import WpsCOMBridge
from .document_session import DocumentSession

logger = logging.getLogger(__name__)


class SessionManager:
    """Manager for WPS application and document sessions."""

    def __init__(self, config: Config):
        """Initialize session manager."""
        self.config = config
        self.apps: Dict[str, WpsCOMBridge] = {}
        self.sessions: Dict[str, DocumentSession] = {}
        self._shutdown = False

    def get_app(self, component: str) -> WpsCOMBridge:
        """Get or create COM bridge for component."""
        if component not in self.apps:
            visible = self.config.display_mode == "visible"
            try:
                self.apps[component] = WpsCOMBridge(component, visible)
                logger.info(f"Created COM bridge for {component}")
            except Exception as e:
                logger.error(f"Failed to create COM bridge for {component}: {e}")
                raise RuntimeError(f"WPS {component} component not available: {e}")

        return self.apps[component]

    def open_document(self, path: str, component: Optional[str] = None) -> DocumentSession:
        """Open existing document and create session."""
        # Determine component from file extension if not specified
        if component is None:
            component = self._detect_component(path)

        app = self.get_app(component)
        doc = app.open_document(path)

        session_id = str(uuid.uuid4())
        session = DocumentSession(
            session_id=session_id,
            document=doc,
            component=component,
            file_path=path,
        )

        self.sessions[session_id] = session
        logger.info(f"Opened document {path} as session {session_id}")

        return session

    def create_document(self, component: str = "wps", template: Optional[str] = None) -> DocumentSession:
        """Create new document and create session."""
        app = self.get_app(component)

        if template:
            doc = app.open_document(template)
        else:
            doc = app.create_document()

        session_id = str(uuid.uuid4())
        session = DocumentSession(
            session_id=session_id,
            document=doc,
            component=component,
            file_path=None,
        )

        self.sessions[session_id] = session
        logger.info(f"Created new document as session {session_id}")

        return session

    def get_session(self, session_id: str) -> Optional[DocumentSession]:
        """Get session by ID."""
        return self.sessions.get(session_id)

    def close_session(self, session_id: str, save: bool = False) -> bool:
        """Close and remove session."""
        session = self.sessions.pop(session_id, None)
        if session:
            session.close(save)
            logger.info(f"Session {session_id} closed")
            return True
        return False

    def close_all(self) -> None:
        """Close all sessions and applications."""
        if self._shutdown:
            return

        self._shutdown = True

        # Close all sessions
        for session_id in list(self.sessions.keys()):
            try:
                self.close_session(session_id, save=False)
            except Exception as e:
                logger.warning(f"Error closing session {session_id}: {e}")

        # Quit all applications
        for component, app in self.apps.items():
            try:
                app.quit()
                logger.info(f"{component} application quit")
            except Exception as e:
                logger.warning(f"Error quitting {component}: {e}")

        self.sessions.clear()
        self.apps.clear()

        logger.info("Session manager shutdown complete")

    def list_sessions(self) -> List[Dict]:
        """List all active sessions."""
        return [session.get_info() for session in self.sessions.values()]

    def get_component_for_extension(self, extension: str) -> str:
        """Get component name for file extension."""
        extension = extension.lower().lstrip(".")

        if extension in ("docx", "doc", "txt", "rtf", "md", "html"):
            return "wps"
        elif extension in ("xlsx", "xls", "csv"):
            return "et"
        elif extension in ("pptx", "ppt"):
            return "wpp"

        return "wps"  # Default

    def _detect_component(self, path: str) -> str:
        """Detect component from file path."""
        ext = Path(path).suffix
        return self.get_component_for_extension(ext)

    def has_active_sessions(self) -> bool:
        """Check if there are active sessions."""
        return len(self.sessions) > 0

    def has_apps(self) -> bool:
        """Check if there are active applications."""
        return len(self.apps) > 0

    def get_app_status(self) -> Dict[str, bool]:
        """Get status of all applications."""
        return {
            component: app.is_initialized()
            for component, app in self.apps.items()
        }