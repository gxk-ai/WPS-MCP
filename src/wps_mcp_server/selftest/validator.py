"""
Self-test system for WPS MCP Server.

Provides automatic validation and correction mechanisms.
"""

import yaml
import json
import logging
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class TestResult(Enum):
    """Test result status."""
    PASS = "pass"
    FAIL = "fail"
    SKIP = "skip"
    ERROR = "error"


@dataclass
class CheckPoint:
    """Definition of a test checkpoint."""
    name: str
    description: str
    phase: int
    validator: str  # Python code to validate
    fixer: str = ""  # Python code to fix
    rollback: str = ""  # Python code to rollback
    max_retries: int = 3
    dependencies: List[str] = field(default_factory=list)


class Validator:
    """Test validator for WPS MCP Server."""

    def __init__(self, checkpoints_dir: Optional[Path] = None):
        """Initialize validator."""
        if checkpoints_dir is None:
            checkpoints_dir = Path(__file__).parent / "checkpoints"

        self.checkpoints_dir = Path(checkpoints_dir)
        self.checkpoints: List[CheckPoint] = []
        self.results: List[Dict] = []
        self.current_phase: int = 0

    def load_checkpoints(self, phase: int) -> List[CheckPoint]:
        """Load checkpoints for a specific phase."""
        yaml_path = self.checkpoints_dir / f"phase{phase}.yaml"

        if not yaml_path.exists():
            logger.warning(f"Checkpoint file not found: {yaml_path}")
            return []

        with open(yaml_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        checkpoints = []
        for cp in data.get("checkpoints", []):
            checkpoint = CheckPoint(
                name=cp["name"],
                description=cp["description"],
                phase=data.get("phase", phase),
                validator=cp["validator"],
                fixer=cp.get("fixer", ""),
                rollback=cp.get("rollback", ""),
                max_retries=cp.get("max_retries", 3),
                dependencies=cp.get("dependencies", []),
            )
            checkpoints.append(checkpoint)

        self.checkpoints = checkpoints
        logger.info(f"Loaded {len(checkpoints)} checkpoints for phase {phase}")
        return checkpoints

    def run_checkpoint(self, checkpoint: CheckPoint) -> TestResult:
        """Run a single checkpoint validation."""
        try:
            # Execute validator code
            validator_result = self._execute_code(checkpoint.validator)

            if validator_result:
                self.results.append({
                    "checkpoint": checkpoint.name,
                    "result": TestResult.PASS.value,
                    "phase": checkpoint.phase,
                    "timestamp": datetime.now().isoformat(),
                })
                return TestResult.PASS

            # Try to fix
            return self._try_fix(checkpoint)

        except Exception as e:
            self.results.append({
                "checkpoint": checkpoint.name,
                "result": TestResult.ERROR.value,
                "error": str(e),
                "phase": checkpoint.phase,
                "timestamp": datetime.now().isoformat(),
            })
            return TestResult.ERROR

    def _try_fix(self, checkpoint: CheckPoint) -> TestResult:
        """Try to fix the checkpoint."""
        if not checkpoint.fixer:
            return TestResult.FAIL

        for retry in range(checkpoint.max_retries):
            logger.info(f"Attempting fix for {checkpoint.name}, attempt {retry + 1}")
            self.results.append({
                "checkpoint": checkpoint.name,
                "attempt": retry + 1,
                "action": "fix",
                "phase": checkpoint.phase,
            })

            try:
                fix_result = self._execute_code(checkpoint.fixer)

                if fix_result:
                    # Re-validate
                    validator_result = self._execute_code(checkpoint.validator)
                    if validator_result:
                        self.results.append({
                            "checkpoint": checkpoint.name,
                            "result": TestResult.PASS.value,
                            "action": "fixed",
                            "phase": checkpoint.phase,
                        })
                        return TestResult.PASS

            except Exception as e:
                logger.warning(f"Fix attempt {retry + 1} failed: {e}")

        # All retries failed, rollback
        if checkpoint.rollback:
            self._execute_code(checkpoint.rollback)

        self.results.append({
            "checkpoint": checkpoint.name,
            "result": TestResult.FAIL.value,
            "phase": checkpoint.phase,
        })
        return TestResult.FAIL

    def _execute_code(self, code: str) -> Any:
        """Execute Python code string."""
        if not code:
            return False

        # Create execution environment
        local_vars: Dict[str, Any] = {}
        global_vars = {
            "__builtins__": __builtins__,
            "Path": Path,
            "subprocess": subprocess,
            "sys": sys,
        }

        try:
            exec(code, global_vars, local_vars)
            return local_vars.get("result", True)
        except Exception as e:
            logger.error(f"Code execution failed: {e}")
            raise

    def run_phase(self, phase: int) -> Dict:
        """Run all checkpoints for a phase."""
        self.current_phase = phase
        checkpoints = self.load_checkpoints(phase)

        phase_results = {
            "phase": phase,
            "started": datetime.now().isoformat(),
            "results": [],
        }

        passed_checkpoints = set()

        for cp in checkpoints:
            # Check dependencies
            deps_passed = all(
                self._get_result(dep) == TestResult.PASS
                for dep in cp.dependencies
            )

            if not deps_passed:
                phase_results["results"].append({
                    "checkpoint": cp.name,
                    "result": TestResult.SKIP.value,
                    "reason": "dependency_not_passed",
                })
                continue

            result = self.run_checkpoint(cp)
            phase_results["results"].append({
                "checkpoint": cp.name,
                "result": result.value,
            })

            if result == TestResult.PASS:
                passed_checkpoints.add(cp.name)

        phase_results["completed"] = datetime.now().isoformat()
        phase_results["summary"] = self._generate_phase_summary(phase_results)

        return phase_results

    def _get_result(self, checkpoint_name: str) -> TestResult:
        """Get result of a checkpoint."""
        for r in self.results:
            if r.get("checkpoint") == checkpoint_name:
                return TestResult(r.get("result", "error"))
        return TestResult.ERROR

    def _generate_phase_summary(self, phase_results: Dict) -> Dict:
        """Generate summary for phase results."""
        results = phase_results["results"]
        total = len(results)

        passed = sum(1 for r in results if r["result"] == "pass")
        failed = sum(1 for r in results if r["result"] == "fail")
        skipped = sum(1 for r in results if r["result"] == "skip")
        errors = sum(1 for r in results if r["result"] == "error")

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "errors": errors,
            "pass_rate": f"{passed / total * 100:.1f}%" if total > 0 else "N/A",
        }

    def run_all(self) -> Dict:
        """Run all phases."""
        all_results = {
            "started": datetime.now().isoformat(),
            "phases": [],
        }

        for phase in range(1, 6):  # Phase 1-5
            phase_result = self.run_phase(phase)
            all_results["phases"].append(phase_result)

        all_results["completed"] = datetime.now().isoformat()
        all_results["summary"] = self._generate_total_summary(all_results)

        return all_results

    def _generate_total_summary(self, all_results: Dict) -> Dict:
        """Generate total summary."""
        total_passed = 0
        total_failed = 0
        total_skipped = 0
        total_errors = 0

        for phase in all_results["phases"]:
            summary = phase.get("summary", {})
            total_passed += summary.get("passed", 0)
            total_failed += summary.get("failed", 0)
            total_skipped += summary.get("skipped", 0)
            total_errors += summary.get("errors", 0)

        total = total_passed + total_failed + total_skipped + total_errors

        return {
            "total": total,
            "passed": total_passed,
            "failed": total_failed,
            "skipped": total_skipped,
            "errors": total_errors,
            "pass_rate": f"{total_passed / total * 100:.1f}%" if total > 0 else "N/A",
        }