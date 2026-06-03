"""Deterministic remediation planning agent for DeltaOps."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from agents.common.io_utils import write_json


def plan_remediation(impact_result: dict[str, Any]) -> dict[str, Any]:
    """Build remediation plan from impact mapping result."""
    patch_files: list[str] = []
    for automation in impact_result.get("impacted_automations", []):
        patch_files.extend(automation.get("recommended_patch_files", []))
    patch_files = sorted(set(patch_files))

    risk_level = impact_result.get("risk_level", "Medium")
    human_review = risk_level in ("High", "Critical")

    return {
        "remediation_type": "rule_config_patch",
        "files_to_patch": patch_files or ["rules/kyc_policy.yaml", "tests/test_kyc_policy.py"],
        "validation_plan": [
            "high volume customer routes to enhanced KYC",
            "high country risk customer routes to enhanced KYC",
            "low risk customer continues normal onboarding",
            "missing documents creates exception",
        ],
        "deployment_path": "staging_first",
        "human_review_required": human_review,
        "status": "RemediationPlanned",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Plan policy remediation.")
    parser.add_argument("--impact", default="outputs/impact_result.json")
    parser.add_argument("--out", default="outputs/remediation_plan.json")
    args = parser.parse_args()

    impact_result = json.loads(Path(args.impact).read_text(encoding="utf-8"))
    result = plan_remediation(impact_result)
    write_json(Path(args.out), result)
    print(f"Remediation planned: {result['remediation_type']}")
    print(f"Files to patch: {', '.join(result['files_to_patch'])}")
    print(f"Written to {args.out}")


if __name__ == "__main__":
    main()