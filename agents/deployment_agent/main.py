"""Mock deployment/staging agent for DeltaOps."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agents.common.io_utils import read_yaml, write_json


def stage_deployment(
    rules_path: str,
    risk_route: dict[str, Any],
    approval_decision: str | None = None,
) -> dict[str, Any]:
    """Simulate Orchestrator asset update and release ticket creation."""
    rules = read_yaml(Path(rules_path))
    threshold = rules.get("enhanced_kyc", {}).get("monthly_volume_threshold", 0)
    version = rules.get("version", "1.0.0")

    route = risk_route.get("route", "")
    requires_approval = route == "human_review_required"

    if requires_approval and approval_decision != "Approved":
        return {
            "status": "PendingApproval",
            "deployment_mode": "mock",
            "message": "Deployment blocked until human approval recorded.",
            "orchestrator_assets": {},
            "tickets": {},
            "notifications": [],
        }

    now = datetime.now(timezone.utc).isoformat()
    return {
        "status": "Staged",
        "deployment_mode": "mock",
        "staged_at": now,
        "environment": "DeltaOps.Staging",
        "orchestrator_assets": {
            "KYC_RULE_VERSION": version,
            "KYC_MONTHLY_VOLUME_THRESHOLD_INR": threshold,
            "DeltaOps.DeploymentMode": "mock",
        },
        "tickets": {
            "jira": {
                "key": "CHG-4821",
                "summary": f"Stage KYC policy v{version} — threshold INR {threshold:,}",
                "status": "Ready for staging",
            },
            "servicenow": {
                "number": "CHG004821",
                "state": "Scheduled",
            },
        },
        "notifications": [
            {
                "channel": "slack",
                "message": f"KYC policy v{version} staged. Threshold: INR {threshold:,}.",
            },
            {
                "channel": "teams",
                "message": "DeltaOps: KYC remediation staged for OnboardingOps review.",
            },
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Mock staging deployment.")
    parser.add_argument("--rules", default="rules/kyc_policy.yaml")
    parser.add_argument("--risk-route", default="outputs/risk_route.json")
    parser.add_argument("--approval", default="Approved")
    parser.add_argument("--out", default="outputs/deployment_status.json")
    args = parser.parse_args()

    risk_route = json.loads(Path(args.risk_route).read_text(encoding="utf-8"))
    approval = args.approval if risk_route.get("route") == "human_review_required" else None
    result = stage_deployment(args.rules, risk_route, approval_decision=approval)
    write_json(Path(args.out), result)
    print(f"Deployment status: {result['status']}")
    print(f"Written to {args.out}")


if __name__ == "__main__":
    main()