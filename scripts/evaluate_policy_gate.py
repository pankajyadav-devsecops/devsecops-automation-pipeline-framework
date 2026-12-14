"""Evaluate IaC security scan and FinOps cost gates for CI/CD pipelines."""

import argparse
import json
import sys
from pathlib import Path


def check_trivy(report_path: Path) -> list[str]:
    """Return blocking findings from a Trivy JSON report."""
    if not report_path.exists():
        return []
    data = json.loads(report_path.read_text(encoding="utf-8"))
    findings: list[str] = []
    for result in data.get("Results", []):
        for misconf in result.get("Misconfigurations", []):
            severity = misconf.get("Severity", "")
            if severity in {"HIGH", "CRITICAL"}:
                findings.append(f"[{severity}] {misconf.get('ID')}: {misconf.get('Title')}")
    return findings


def check_infracost(report_path: Path, max_monthly_delta: float) -> tuple[bool, float]:
    """Verify estimated monthly cost delta does not exceed the budget cap."""
    if not report_path.exists():
        return True, 0.0
    data = json.loads(report_path.read_text(encoding="utf-8"))
    diff_cost = float(data.get("diffTotalMonthlyCost") or data.get("totalMonthlyCost") or 0.0)
    return diff_cost <= max_monthly_delta, diff_cost


def main() -> int:
    parser = argparse.ArgumentParser(description="DevSecOps CI/CD policy & cost gate evaluator.")
    parser.add_argument("--trivy-report", type=Path, default=Path("trivy-results.json"))
    parser.add_argument("--infracost-report", type=Path, default=Path("infracost-report.json"))
    parser.add_argument("--max-monthly-delta", type=float, default=500.0)
    args = parser.parse_args()

    blocking = check_trivy(args.trivy_report)
    if blocking:
        print("Security gate failed due to HIGH/CRITICAL misconfigurations:")
        for item in blocking:
            print(f"  - {item}")
        return 1

    within_budget, monthly_delta = check_infracost(args.infracost_report, args.max_monthly_delta)
    if not within_budget:
        print(
            f"FinOps gate failed: estimated monthly delta ${monthly_delta:.2f} "
            f"exceeds threshold ${args.max_monthly_delta:.2f}."
        )
        return 1

    print(f"All DevSecOps gates passed (estimated monthly delta: ${monthly_delta:.2f}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
