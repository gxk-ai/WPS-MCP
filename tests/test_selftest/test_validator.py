"""
Tests for selftest module.
"""

import pytest
from pathlib import Path


class TestValidator:
    """Tests for Validator."""

    def test_validator_init(self):
        """Test Validator initialization."""
        from wps_mcp_server.selftest.validator import Validator

        validator = Validator()

        assert validator.checkpoints == []
        assert validator.results == []

    def test_load_checkpoints_file_not_found(self):
        """Test loading checkpoints when file doesn't exist."""
        from wps_mcp_server.selftest.validator import Validator

        validator = Validator(Path("nonexistent"))

        checkpoints = validator.load_checkpoints(1)

        assert checkpoints == []

    def test_test_result_enum(self):
        """Test TestResult enum."""
        from wps_mcp_server.selftest.validator import TestResult

        assert TestResult.PASS.value == "pass"
        assert TestResult.FAIL.value == "fail"
        assert TestResult.SKIP.value == "skip"
        assert TestResult.ERROR.value == "error"


class TestAutoFixer:
    """Tests for AutoFixer."""

    def test_fixer_init(self):
        """Test AutoFixer initialization."""
        from wps_mcp_server.selftest.fixer import AutoFixer

        fixer = AutoFixer()

        assert fixer.FIX_STRATEGIES is not None

    def test_diagnose_missing_file(self):
        """Test diagnosing missing file error."""
        from wps_mcp_server.selftest.fixer import AutoFixer

        fixer = AutoFixer()

        error = FileNotFoundError("test.txt")
        error_type = fixer.diagnose(error)

        assert error_type == "missing_file"

    def test_diagnose_import_error(self):
        """Test diagnosing import error."""
        from wps_mcp_server.selftest.fixer import AutoFixer

        fixer = AutoFixer()

        error = ImportError("No module named 'test'")
        error_type = fixer.diagnose(error)

        assert error_type == "missing_import"

    def test_diagnose_unknown(self):
        """Test diagnosing unknown error."""
        from wps_mcp_server.selftest.fixer import AutoFixer

        fixer = AutoFixer()

        error = Exception("Unknown error")
        error_type = fixer.diagnose(error)

        assert error_type == "unknown"


class TestRollbackManager:
    """Tests for RollbackManager."""

    def test_rollback_init(self):
        """Test RollbackManager initialization."""
        from wps_mcp_server.selftest.rollback import RollbackManager

        manager = RollbackManager(".test_rollback")

        assert manager.snapshots == []

    def test_list_snapshots(self):
        """Test listing snapshots."""
        from wps_mcp_server.selftest.rollback import RollbackManager

        manager = RollbackManager(".test_rollback")

        result = manager.list_snapshots()

        assert result == []


class TestReporter:
    """Tests for TestReporter."""

    def test_reporter_init(self):
        """Test TestReporter initialization."""
        from wps_mcp_server.selftest.reporter import TestReporter

        reporter = TestReporter(".test_reports")

        assert reporter.test_results == []

    def test_add_result(self):
        """Test adding result."""
        from wps_mcp_server.selftest.reporter import TestReporter

        reporter = TestReporter(".test_reports")

        reporter.add_result(1, "test_checkpoint", "pass")

        assert len(reporter.test_results) == 1
        assert reporter.test_results[0]["checkpoint"] == "test_checkpoint"

    def test_generate_summary(self):
        """Test summary generation."""
        from wps_mcp_server.selftest.reporter import TestReporter

        reporter = TestReporter(".test_reports")

        reporter.add_result(1, "cp1", "pass")
        reporter.add_result(1, "cp2", "fail")

        summary = reporter._generate_summary()

        assert summary["total"] == 2
        assert summary["passed"] == 1
        assert summary["failed"] == 1