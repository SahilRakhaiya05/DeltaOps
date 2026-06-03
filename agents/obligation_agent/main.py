"""Universal obligation extraction agent."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from agents.common.io_utils import read_text, write_json
from agents.obligation_agent.extractors import extract_for_domain
from core.domain_registry import detect_domain


def extract_obligations(policy_text: str, domain: str | None = None) -> dict[str, Any]:
    domain = domain or detect_domain(policy_text)
    obligations = extract_for_domain(domain, policy_text)
    return {
        "domain": domain,
        "obligations": obligations,
        "status": "ObligationsExtracted" if obligations else "NoObligationsFound",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract policy obligations.")
    parser.add_argument("--policy", default="sample_data/policy_change_examples/kyc_policy_update.txt")
    parser.add_argument("--domain", default=None)
    parser.add_argument("--out", default="outputs/obligations.json")
    args = parser.parse_args()

    policy_text = read_text(Path(args.policy))
    result = extract_obligations(policy_text, args.domain)
    write_json(Path(args.out), result)
    print(f"[{result['domain']}] Extracted {len(result['obligations'])} obligations")


if __name__ == "__main__":
    main()