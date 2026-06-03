"""End-to-end case runner — delegates to full CaseEngine."""

from __future__ import annotations

import argparse
from pathlib import Path

from core.case_engine import CaseEngine
from core.case_store import CaseStore
from agents.common.io_utils import read_text

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run full DeltaOps case flow.")
    parser.add_argument("--policy", default="sample_data/policy_change_examples/kyc_policy_update.txt")
    parser.add_argument("--out-dir", default="outputs")
    parser.add_argument("--case-id", default="DOP-2026-001")
    parser.add_argument("--approval", default="Approved")
    parser.add_argument("--auto-approve", action="store_true", default=True)
    args = parser.parse_args()

    engine = CaseEngine(CaseStore(ROOT / "data"), ROOT)
    policy_text = read_text(ROOT / args.policy)
    case = engine.create_case(policy_text, "email", "ComplianceOps", case_id=args.case_id)

    if case.get("status") == "HumanReviewRequired" and args.auto_approve:
        case = engine.approve_case(args.case_id, args.approval)

    print(f"Case {case['case_id']} completed: {case['status']}")
    print(f"Risk: {case.get('risk_level')} | Artifacts in outputs/{case['case_id']}/")


if __name__ == "__main__":
    main()