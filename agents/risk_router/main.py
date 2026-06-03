"""Deterministic risk routing agent for DeltaOps."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def route_risk(
    impact_result: dict[str, Any],
    test_result: dict[str, Any],
    domain: str = "banking_kyc",
) -> dict[str, Any]:
    """Decide auto-stage vs human review vs escalation."""
    risk_score = impact_result.get("risk_score", 0)
    risk_level = impact_result.get("risk_level", "Medium")

    if test_result.get("status") != "Passed":
        return {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "route": "retry_patch",
            "reason": "Validation failed; loop back to coding agent patch stage.",
        }

    if risk_score >= 80:
        route = "escalate"
        reason = "Critical regulated change requires compliance board escalation."
    elif risk_score >= 50:
        route = "human_review_required"
        reason = (
            "Customer-facing regulated KYC automation changed and all tests passed, "
            "but compliance approval is required before staging."
        )
    elif risk_score >= 25:
        route = "auto_stage_notify"
        reason = "Medium-risk change auto-staged with owner notification."
    else:
        route = "auto_stage"
        reason = "Low-risk config change auto-staged."

    # Tests passing reduces effective concern (PRD: -10 when all pass)
    if test_result.get("failed", 1) == 0:
        reason += " All regression tests passed."

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
        "route": route,
        "reason": reason,
        "domain": domain,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Route case by risk level.")
    parser.add_argument("--impact", default="outputs/impact_result.json")
    parser.add_argument("--test-report", default="outputs/test_report.json")
    parser.add_argument("--out", default="outputs/risk_route.json")
    args = parser.parse_args()

    impact_result = json.loads(Path(args.impact).read_text(encoding="utf-8"))
    test_result = json.loads(Path(args.test_report).read_text(encoding="utf-8"))
    result = route_risk(impact_result, test_result, domain=impact_result.get("case_domain", "banking_kyc"))

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")

    print(f"Risk route: {result['route']} ({result['risk_level']}, score {result['risk_score']})")
    print(f"Written to {args.out}")


if __name__ == "__main__":
    main()