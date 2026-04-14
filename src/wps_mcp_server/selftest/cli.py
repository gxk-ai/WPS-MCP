"""
Self-test CLI entry point.

Provides command-line interface for running self-tests.
"""

import argparse
import sys
import json
from pathlib import Path

from .validator import Validator
from .reporter import TestReporter
from .rollback import RollbackManager


def main():
    """Main entry point for self-test CLI."""
    parser = argparse.ArgumentParser(
        prog="wps-mcp-selftest",
        description="Self-test system for WPS MCP Server"
    )

    parser.add_argument(
        "--phase",
        type=int,
        default=None,
        help="Phase number to test (1-5), or omit for all phases"
    )

    parser.add_argument(
        "--report",
        action="store_true",
        help="Generate test report"
    )

    parser.add_argument(
        "--rollback",
        type=str,
        default=None,
        help="Rollback to specified snapshot name"
    )

    parser.add_argument(
        "--rollback-last",
        action="store_true",
        help="Rollback to last snapshot"
    )

    parser.add_argument(
        "--list-snapshots",
        action="store_true",
        help="List all available snapshots"
    )

    parser.add_argument(
        "--output-dir",
        type=str,
        default="reports",
        help="Output directory for reports"
    )

    parser.add_argument(
        "--checkpoints-dir",
        type=str,
        default=None,
        help="Custom checkpoints directory"
    )

    args = parser.parse_args()

    # Handle rollback commands
    if args.rollback:
        manager = RollbackManager()
        success = manager.rollback_to(args.rollback)
        if success:
            print(f"Successfully rolled back to {args.rollback}")
        else:
            print(f"Failed to rollback to {args.rollback}")
            sys.exit(1)
        return

    if args.rollback_last:
        manager = RollbackManager()
        success = manager.rollback_last()
        if success:
            print("Successfully rolled back to last snapshot")
        else:
            print("No snapshots available for rollback")
            sys.exit(1)
        return

    if args.list_snapshots:
        manager = RollbackManager()
        snapshots = manager.list_snapshots()
        if snapshots:
            print("Available snapshots:")
            for s in snapshots:
                print(f"  - {s['name']} (Phase {s['phase']}, Step {s['step']})")
        else:
            print("No snapshots available")
        return

    # Run validation
    checkpoints_dir = Path(args.checkpoints_dir) if args.checkpoints_dir else None
    validator = Validator(checkpoints_dir)
    reporter = TestReporter(args.output_dir)

    if args.phase:
        print(f"Running Phase {args.phase} validation...")
        results = validator.run_phase(args.phase)
        reporter.add_phase_results(results)

        summary = results.get("summary", {})
        print(f"\nPhase {args.phase} Results:")
        print(f"  Total: {summary.get('total', 0)}")
        print(f"  Passed: {summary.get('passed', 0)}")
        print(f"  Failed: {summary.get('failed', 0)}")
        print(f"  Skipped: {summary.get('skipped', 0)}")
        print(f"  Errors: {summary.get('errors', 0)}")
        print(f"  Pass Rate: {summary.get('pass_rate', 'N/A')}")
    else:
        print("Running all phases validation...")
        results = validator.run_all()

        for phase_result in results.get("phases", []):
            reporter.add_phase_results(phase_result)
            phase_num = phase_result.get("phase")
            summary = phase_result.get("summary", {})
            print(f"\nPhase {phase_num} Results:")
            print(f"  Passed: {summary.get('passed', 0)}/{summary.get('total', 0)}")

        total_summary = results.get("summary", {})
        print("\n=== Overall Results ===")
        print(f"  Total: {total_summary.get('total', 0)}")
        print(f"  Passed: {total_summary.get('passed', 0)}")
        print(f"  Failed: {total_summary.get('failed', 0)}")
        print(f"  Pass Rate: {total_summary.get('pass_rate', 'N/A')}")

    # Generate report if requested
    if args.report:
        report_path = reporter.generate_report()
        print(f"\nReport generated: {report_path}")

    # Exit with error code if any failures
    total_failed = sum(
        r.get("summary", {}).get("failed", 0) + r.get("summary", {}).get("errors", 0)
        for r in results.get("phases", [results]) if "phases" in results
    ) if "phases" in results else (
        results.get("summary", {}).get("failed", 0) + results.get("summary", {}).get("errors", 0)
    )

    if total_failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()