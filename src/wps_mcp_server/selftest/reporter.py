"""
Test report generator for WPS MCP Server self-test.

Generates JSON and Markdown format test reports.
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict

logger = logging.getLogger(__name__)


class TestReporter:
    """Generator for test reports."""

    def __init__(self, output_dir: str = "reports"):
        """Initialize reporter."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.test_results: List[Dict] = []

    def add_result(self, phase: int, checkpoint: str, result: str, details: Dict = None) -> None:
        """Add a test result."""
        self.test_results.append({
            "phase": phase,
            "checkpoint": checkpoint,
            "result": result,
            "timestamp": datetime.now().isoformat(),
            "details": details or {},
        })

    def add_phase_results(self, phase_results: Dict) -> None:
        """Add results from a phase."""
        for r in phase_results.get("results", []):
            self.test_results.append({
                "phase": phase_results["phase"],
                "checkpoint": r["checkpoint"],
                "result": r["result"],
                "timestamp": datetime.now().isoformat(),
                "details": r,
            })

    def generate_report(self) -> str:
        """
        Generate complete test report.

        Returns:
            Path to generated JSON report
        """
        report = {
            "generated_at": datetime.now().isoformat(),
            "summary": self._generate_summary(),
            "details": self.test_results,
            "recommendations": self._generate_recommendations(),
        }

        # Save JSON report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = self.output_dir / f"test_report_{timestamp}.json"

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        # Save Markdown report
        md_content = self._generate_markdown(report)
        md_path = self.output_dir / f"test_report_{timestamp}.md"

        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)

        logger.info(f"Generated reports: {json_path}, {md_path}")
        return str(json_path)

    def _generate_summary(self) -> Dict:
        """Generate summary statistics."""
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r["result"] == "pass")
        failed = sum(1 for r in self.test_results if r["result"] == "fail")
        errors = sum(1 for r in self.test_results if r["result"] == "error")
        skipped = sum(1 for r in self.test_results if r["result"] == "skip")

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "skipped": skipped,
            "pass_rate": f"{passed / total * 100:.1f}%" if total > 0 else "N/A",
        }

    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations based on failures."""
        recommendations = []

        failed_checkpoints = [
            r for r in self.test_results
            if r["result"] in ["fail", "error"]
        ]

        for r in failed_checkpoints:
            checkpoint = r["checkpoint"]
            details = r.get("details", {})
            error = details.get("error", "Unknown error")
            recommendations.append(f"检查 {checkpoint}: {error}")

        # General recommendations
        if failed_checkpoints:
            recommendations.append("建议重新运行自我测试以确认修复")

        return recommendations

    def _generate_markdown(self, report: Dict) -> str:
        """Generate Markdown format report."""
        lines = [
            "# WPS MCP Server 自我测试报告",
            "",
            f"**生成时间**: {report['generated_at']}",
            "",
            "## 测试摘要",
            "",
            f"- **总测试数**: {report['summary']['total']}",
            f"- **通过**: {report['summary']['passed']}",
            f"- **失败**: {report['summary']['failed']}",
            f"- **错误**: {report['summary']['errors']}",
            f"- **跳过**: {report['summary']['skipped']}",
            f"- **通过率**: {report['summary']['pass_rate']}",
            "",
            "## 详细结果",
            "",
        ]

        # Group by phase
        phases: Dict[int, List] = {}
        for r in report["details"]:
            phase = r["phase"]
            if phase not in phases:
                phases[phase] = []
            phases[phase].append(r)

        for phase in sorted(phases.keys()):
            lines.append(f"### Phase {phase}")
            lines.append("")

            for r in phases[phase]:
                status_icon = {
                    "pass": "✅",
                    "fail": "❌",
                    "error": "⚠️",
                    "skip": "⏭️",
                }.get(r["result"], "❓")

                lines.append(f"- {status_icon} `{r['checkpoint']}`: {r['result']}")

            lines.append("")

        if report["recommendations"]:
            lines.append("## 建议")
            lines.append("")

            for rec in report["recommendations"]:
                lines.append(f"- {rec}")

            lines.append("")

        return "\n".join(lines)

    def clear(self) -> None:
        """Clear all test results."""
        self.test_results.clear()