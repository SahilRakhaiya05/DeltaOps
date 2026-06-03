"""Process policy changes across all enterprise domains."""

from __future__ import annotations

import argparse
from pathlib import Path
from uuid import uuid4

from core.case_engine import CaseEngine
from core.case_store import CaseStore
from core.domain_registry import DOMAIN_CONFIG, list_domains
from agents.common.io_utils import read_text

ROOT = Path(__file__).resolve().parents[2]


def process_all_domains(
    auto_approve: bool = False,
    store: CaseStore | None = None,
) -> list[dict]:
    """Run full remediation lifecycle for each domain's current policy change."""
    case_store = store or CaseStore(ROOT / "data")
    engine = CaseEngine(case_store, ROOT)
    results = []
    for domain_id, cfg in DOMAIN_CONFIG.items():
        policy_path = ROOT / cfg["demo_policy"]
        if not policy_path.exists():
            continue
        case_id = f"DOP-{uuid4().hex[:4].upper()}"
        owner = cfg.get("department", "ComplianceOps").split()[0] + "Ops"
        case = engine.create_case(read_text(policy_path), "api", owner, case_id=case_id)
        if case.get("status") == "HumanReviewRequired" and auto_approve:
            case = engine.approve_case(case_id, "Approved")
        results.append({
            "domain": domain_id,
            "case_id": case_id,
            "status": case.get("status"),
            "risk_level": case.get("risk_level"),
            "impacted": len(case.get("impact", {}).get("impacted_automations", [])),
        })
        print(f"  {cfg['icon']} {domain_id}: {case.get('status')} (risk {case.get('risk_level')}, {results[-1]['impacted']} bots)")
    return results


def run_all_domains(auto_approve: bool = False, store: CaseStore | None = None) -> list[dict]:
    """Backward-compatible alias."""
    return process_all_domains(auto_approve=auto_approve, store=store)


def main() -> None:
    parser = argparse.ArgumentParser(description="Process all domain policy changes.")
    parser.add_argument("--list", action="store_true", help="List supported domains")
    parser.add_argument("--approve", action="store_true", help="Auto-approve human review cases")
    args = parser.parse_args()

    if args.list:
        for d in list_domains():
            print(f"{d['icon']} {d['id']}: {d['display_name']}")
        return

    print("DeltaOps — processing all domain policy changes\n")
    results = process_all_domains(auto_approve=args.approve)
    done = sum(1 for r in results if r["status"] in ("Closed", "Staged", "AuditGenerated"))
    print(f"\n{done}/{len(results)} domains remediated")


if __name__ == "__main__":
    main()