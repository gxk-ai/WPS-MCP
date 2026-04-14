"""
Self-test module for WPS MCP Server.
"""

from typing import Dict
from .validator import Validator, TestResult, CheckPoint
from .fixer import AutoFixer, diagnose_and_fix
from .rollback import RollbackManager
from .reporter import TestReporter
from .cli import main as run_cli


__all__ = [
    "Validator",
    "TestResult",
    "CheckPoint",
    "AutoFixer",
    "diagnose_and_fix",
    "RollbackManager",
    "TestReporter",
    "run_cli",
    "run_self_test",
]


def run_self_test(phase: int = None, output_dir: str = "reports") -> Dict:
    """
    Convenience function to run self-test.

    Args:
        phase: Phase number to test (None for all)
        output_dir: Directory for test reports

    Returns:
        Test results dictionary
    """
    validator = Validator()
    reporter = TestReporter(output_dir)

    if phase:
        results = validator.run_phase(phase)
        reporter.add_phase_results(results)
    else:
        results = validator.run_all()
        for phase_results in results.get("phases", []):
            reporter.add_phase_results(phase_results)

    reporter.generate_report()
    return results