"""Deterministic change intake agent for DeltaOps."""

from __future__ import annotations

import argparse
import re
from datetime import date
from pathlib import Path
from typing import Any

from agents.common.io_utils import read_text, write_json

from core.domain_registry import detect_domain

DEADLINE_PATTERN = re.compile(r"effective\s+(\d{4}-\d{2}-\d{2})", re.I)

TITLE_MAP = {
    "banking_kyc": "Enhanced KYC threshold update",
    "procurement": "Procurement approval threshold update",
    "hr": "HR onboarding policy update",
    "banking_credit": "Credit policy update",
}


def parse_intake(source: dict[str, Any]) -> dict[str, Any]:
    """Normalize an incoming policy change into structured case fields."""
    raw_text = source.get("raw_text", "")
    text_lower = raw_text.lower()
    domain = detect_domain(raw_text)

    deadline_match = DEADLINE_PATTERN.search(raw_text)
    deadline = deadline_match.group(1) if deadline_match else None

    title = TITLE_MAP.get(domain, "Policy change update")

    owner = source.get("source_name", "ComplianceOps")
    if "owner:" in text_lower:
        for line in raw_text.splitlines():
            if line.lower().startswith("owner:"):
                owner = line.split(":", 1)[1].strip()
                break

    priority = "High" if domain == "banking_kyc" else "Medium"
    summary = (
        "New policy change requires automation remediation for impacted bots and rules. "
        f"Domain detected: {domain}."
    )

    return {
        "title": title,
        "domain": domain,
        "deadline": deadline,
        "case_priority": priority,
        "owner": owner,
        "source_type": source.get("source_type", "manual"),
        "received_at": source.get("received_at", date.today().isoformat()),
        "summary": summary,
        "status": "IntakeParsed",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse policy change intake.")
    parser.add_argument(
        "--policy",
        default="sample_data/policy_change_examples/kyc_policy_update.txt",
    )
    parser.add_argument("--out", default="outputs/intake_result.json")
    args = parser.parse_args()

    source = {
        "source_type": "email",
        "source_name": "ComplianceOps",
        "raw_text": read_text(Path(args.policy)),
        "received_at": "2026-06-28T10:00:00+05:30",
    }
    result = parse_intake(source)
    write_json(Path(args.out), result)
    print(f"Intake parsed: {result['title']} ({result['domain']})")
    print(f"Written to {args.out}")


if __name__ == "__main__":
    main()