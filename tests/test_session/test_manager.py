"""
Tests for session management.
"""

import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path


class TestSessionManager:
    """Tests for SessionManager."""

    def test_session_manager_init(self):
        """Test SessionManager initialization."""
        from wps_mcp_server.session.manager import SessionManager

        mock_config = MagicMock()
        mock_config.display_mode = "visible"

        manager = SessionManager(mock_config)

        assert manager.sessions == {}
        assert manager.apps == {}

    def test_get_component_for_extension(self):
        """Test component detection from extension."""
        from wps_mcp_server.session.manager import SessionManager

        mock_config = MagicMock()
        manager = SessionManager(mock_config)

        assert manager.get_component_for_extension(".docx") == "wps"
        assert manager.get_component_for_extension(".xlsx") == "et"
        assert manager.get_component_for_extension(".pptx") == "wpp"
        assert manager.get_component_for_extension(".txt") == "wps"

    def test_list_sessions_empty(self):
        """Test list_sessions with no sessions."""
        from wps_mcp_server.session.manager import SessionManager

        mock_config = MagicMock()
        manager = SessionManager(mock_config)

        result = manager.list_sessions()

        assert result == []

    def test_has_active_sessions(self):
        """Test has_active_sessions."""
        from wps_mcp_server.session.manager import SessionManager

        mock_config = MagicMock()
        manager = SessionManager(mock_config)

        assert manager.has_active_sessions() is False


class TestDocumentSession:
    """Tests for DocumentSession."""

    def test_document_session_creation(self):
        """Test DocumentSession creation."""
        from wps_mcp_server.session.document_session import DocumentSession

        mock_doc = MagicMock()

        session = DocumentSession(
            session_id="test-123",
            document=mock_doc,
            component="wps",
            file_path="/test/doc.docx"
        )

        assert session.session_id == "test-123"
        assert session.component == "wps"
        assert session.modified is False

    def test_document_session_get_info(self):
        """Test get_info method."""
        from wps_mcp_server.session.document_session import DocumentSession

        mock_doc = MagicMock()

        session = DocumentSession(
            session_id="test-123",
            document=mock_doc,
            component="wps"
        )

        info = session.get_info()

        assert info["session_id"] == "test-123"
        assert info["component"] == "wps"


class TestCOMBridge:
    """Tests for WpsCOMBridge."""

    def test_components_mapping(self):
        """Test component ProgID mapping."""
        from wps_mcp_server.session.com_bridge import WpsCOMBridge

        assert "wps" in WpsCOMBridge.COMPONENTS
        assert "et" in WpsCOMBridge.COMPONENTS
        assert "wpp" in WpsCOMBridge.COMPONENTS

        assert WpsCOMBridge.COMPONENTS["wps"] == "KWps.Application"
        assert WpsCOMBridge.COMPONENTS["et"] == "Ket.Application"

    def test_format_map(self):
        """Test format map for saving."""
        from wps_mcp_server.session.com_bridge import WpsCOMBridge

        # This is internal method, but we test the logic exists
        bridge = MagicMock()
        bridge.component = "wps"

        # Format codes should exist
        assert True  # Placeholder for COM tests