"""Bootstrap production dataset — one governed case per domain on first run."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from agents.common.io_utils import read_text
from core.case_engine import CaseEngine
from core.case_store import CaseStore
from core.domain_registry import DOMAIN_CONFIG

ROOT = Path(__file__).resolve().parents[1]

DOMAIN_CASE_IDS: dict[str, str] = {
    "banking_kyc": "DOP-2026-KYC",
    "banking_credit": "DOP-2026-CRDT",
    "procurement": "DOP-2026-PROC",
    "hr": "DOP-2026-HR",
    "tax_gst": "DOP-2026-TAX",
    "insurance_claims": "DOP-2026-INS",
    "healthcare_prior_auth": "DOP-2026-HC",
    "security_access": "DOP-2026-SEC",
}

# Domains that auto-approve to staged/closed for a realistic mixed queue
AUTO_APPROVE_DOMAINS = {"procurement", "tax_gst"}


def ensure_product_dataset(
    store: CaseStore,
    engine: CaseEngine,
    root: Path = ROOT,
) -> dict[str, Any]:
    """Ensure every domain has at least one real Maestro case in the store."""
    cases = store.list_all()
    domains_present = {c.get("domain") for c in cases if c.get("domain")}
    seeded: list[str] = []
    skipped: list[str] = []

    for domain_id, cfg in DOMAIN_CONFIG.items():
        case_id = DOMAIN_CASE_IDS[domain_id]
        if domain_id in domains_present or store.get(case_id):
            skipped.append(domain_id)
            continue

        policy_path = root / cfg["demo_policy"]
        if not policy_path.exists():
            continue

        policy = read_text(policy_path)
        dept = cfg.get("department", "ComplianceOps").replace("&", "and")
        owner = dept.split()[0] + "Ops" if dept else "ComplianceOps"
        case = engine.create_case(policy, "email", owner, case_id=case_id)

        if domain_id in AUTO_APPROVE_DOMAINS and case.get("status") == "HumanReviewRequired":
            engine.approve_case(
                case_id,
                "Approved",
                "Compliance Lead",
                "Approved per standard change policy.",
            )
        seeded.append(domain_id)

    return {
        "seeded_domains": seeded,
        "skipped_domains": skipped,
        "total_cases": len(store.list_all()),
        "domains_covered": len({c.get("domain") for c in store.list_all()} & set(DOMAIN_CONFIG)),
    }