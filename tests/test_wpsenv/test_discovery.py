"""
Tests for WPS environment detection.
"""

import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock


class TestDiscovery:
    """Tests for WPS discovery functions."""

    def test_detect_wps_installation_returns_dict(self):
        """Test that detect_wps_installation returns a dict."""
        from wps_mcp_server.wpsenv.discovery import detect_wps_installation

        result = detect_wps_installation()

        assert isinstance(result, dict)
        assert "wps_root" in result

    def test_detect_wps_installation_has_expected_keys(self):
        """Test that result has expected keys."""
        from wps_mcp_server.wpsenv.discovery import detect_wps_installation

        result = detect_wps_installation()

        expected_keys = ["wps_root", "version", "components", "error"]
        for key in expected_keys:
            assert key in result

    @patch("wps_mcp_server.wpsenv.discovery.STANDARD_PATHS")
    def test_detect_from_standard_path(self, mock_paths):
        """Test detection from standard path."""
        mock_path = MagicMock()
        mock_path.exists.return_value = True
        mock_paths.__iter__ = lambda self: iter([mock_path])

        from wps_mcp_server.wpsenv.discovery import detect_wps_installation

        result = detect_wps_installation()

        assert result["wps_root"] is not None or result["error"] is not None


class TestVersion:
    """Tests for version functions."""

    def test_parse_version_string(self):
        """Test version string parsing."""
        from wps_mcp_server.wpsenv.version import parse_version_string

        result = parse_version_string("2026.1.0")

        assert result["year"] == 2026
        assert result["major"] == 1
        assert result["minor"] == 0

    def test_parse_version_string_semantic(self):
        """Test semantic version parsing."""
        from wps_mcp_server.wpsenv.version import parse_version_string

        result = parse_version_string("12.1.0.123")

        assert result["major"] == 12
        assert result["minor"] == 1
        assert result["patch"] == 0

    def test_compare_versions(self):
        """Test version comparison."""
        from wps_mcp_server.wpsenv.version import compare_versions

        assert compare_versions("2026", "2025") == 1
        assert compare_versions("2025", "2026") == -1
        assert compare_versions("12.1", "12.1") == 0


class TestComponent:
    """Tests for component functions."""

    def test_get_component_progid(self):
        """Test ProgID retrieval."""
        from wps_mcp_server.wpsenv.discovery import get_component_progid

        assert get_component_progid("wps") == "KWps.Application"
        assert get_component_progid("et") == "Ket.Application"
        assert get_component_progid("wpp") == "KWpp.Application"