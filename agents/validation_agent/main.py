"""Universal validation agent — domain-aware policy regression."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from agents.common.io_utils import read_yaml, write_json
from agents.common.models import ValidationReport, ValidationScenarioResult
from agents.validation_agent.validators import evaluate_entity, get_scenarios
from core.domain_registry import detect_domain, get_domain_config

# Backward-compatible KYC alias
def evaluate_customer(customer: dict, rules: dict) -> dict:
    result = evaluate_entity("banking_kyc", customer, rules)
    return {
        "standard_onboarding": result.get("standard_onboarding", False),
        "enhanced_kyc_required": result.get("enhanced_kyc_required", False),
        "exception_required": result.get("exception_required", False),
        "reasons": result.get("reasons", []),
    }


def run_validation(
    rules: dict,
    report_path: str = "outputs/test_report.json",
    domain: str = "banking_kyc",
) -> ValidationReport:
    scenarios_cfg = get_scenarios(domain)
    results: list[ValidationScenarioResult] = []

    for scenario in scenarios_cfg:
        actual = evaluate_entity(domain, scenario["entity"], rules)
        passed = bool(scenario["check"](actual))
        results.append(ValidationScenarioResult(
            name=scenario["name"], passed=passed,
            expected={"check": "domain_rule"}, actual=actual,
        ))

    passed_count = sum(1 for s in results if s.passed)
    failed_count = len(results) - passed_count
    return ValidationReport(
        status="Passed" if failed_count == 0 else "Failed",
        total=len(results), passed=passed_count, failed=failed_count,
        report_path=report_path, scenarios=results,
    )


def run_validation_for_domain(domain: str, rules_path: Path, report_path: str) -> ValidationReport:
    rules = read_yaml(rules_path)
    return run_validation(rules, report_path=report_path, domain=domain)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run universal policy validation.")
    parser.add_argument("--rules", default=None)
    parser.add_argument("--domain", default=None)
    parser.add_argument("--out", default="outputs/test_report.json")
    args = parser.parse_args()

    domain = args.domain or "banking_kyc"
    rules_file = args.rules or get_domain_config(domain)["rules_file"]
    report = run_validation_for_domain(domain, Path(rules_file), args.out)
    write_json(Path(args.out), report.to_dict())
    print(f"[{domain}] Validation {report.status}: {report.passed}/{report.total}")


if __name__ == "__main__":
    main()