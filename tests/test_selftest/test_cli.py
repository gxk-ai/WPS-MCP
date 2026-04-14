"""
Tests for self-test CLI.
"""

import pytest
import subprocess
import sys


class TestSelfTestCLI:
    """Tests for self-test CLI."""

    def test_cli_module_importable(self):
        """Test CLI module can be imported."""
        from wps_mcp_server.selftest import run_cli

        assert run_cli is not None

    def test_cli_help(self):
        """Test CLI help output."""
        result = subprocess.run(
            [sys.executable, "-m", "wps_mcp_server.selftest.cli", "--help"],
            capture_output=True,
            text=True
        )

        assert "self-test" in result.stdout.lower()


class TestRunSelfTestFunction:
    """Tests for run_self_test function."""

    def test_run_self_test_importable(self):
        """Test run_self_test function can be imported."""
        from wps_mcp_server.selftest import run_self_test

        assert run_self_test is not None