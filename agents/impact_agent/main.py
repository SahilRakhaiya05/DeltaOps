"""Universal impact mapping agent for DeltaOps."""

from __future__ import annotations

import argparse
from pathlib import Path

from agents.common.io_utils import read_csv, read_text, write_json
from agents.common.models import ImpactResult, ImpactedAutomation
from core.domain_registry import DOMAIN_CONFIG, detect_domain, get_domain_config

__all__ = ["map_impact", "detect_domain", "extract_matched_keywords", "calculate_risk_score"]


def extract_matched_keywords(policy_text: str, domain: str) -> list[str]:
    cfg = get_domain_config(domain)
    text_lower = policy_text.lower()
    return [kw for kw in cfg["keywords"] if kw in text_lower]


def is_automation_impacted(
    automation: dict[str, str],
    process_by_id: dict[str, dict[str, str]],
    domain: str,
    matched_keywords: list[str],
) -> tuple[bool, str]:
    process = process_by_id.get(automation["process_id"], {})
    process_domain = process.get("domain", "")
    rule_files = automation.get("rule_files", "")
    cfg = get_domain_config(domain)

    if process_domain in cfg["process_domains"]:
        return True, f"Process domain {process_domain} matches policy domain {domain}."

    for marker in cfg["rule_markers"]:
        if marker in rule_files:
            return True, f"Automation references {marker} rule configuration."

    if matched_keywords:
        file_text = f"{rule_files} {automation.get('test_files', '')}".lower()
        if any(kw in file_text for kw in matched_keywords):
            return True, "Policy keywords match automation configuration files."

    return False, ""


def calculate_risk_score(
    impacted: list[ImpactedAutomation],
    processes: list[dict[str, str]],
    domain: str,
    automations: list[dict[str, str]],
    obligations: int = 1,
    tests_exist: bool = True,
    deadline_within_14_days: bool = False,
) -> tuple[int, str]:
    """Calculate risk score per PRD formula."""
    process_by_id = {p["process_id"]: p for p in processes}
    automation_by_id = {a["automation_id"]: a for a in automations}
    cfg = get_domain_config(domain)

    score = 0
    impacted_processes: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in impacted:
        if item.automation_id not in automation_by_id:
            continue
        pid = automation_by_id[item.automation_id]["process_id"]
        if pid in seen:
            continue
        seen.add(pid)
        impacted_processes.append(process_by_id[pid])

    if any(p.get("customer_facing") == "true" for p in impacted_processes) or cfg.get("customer_facing"):
        score += 25
    if any(p.get("regulated") == "true" for p in impacted_processes) or cfg.get("regulated"):
        score += 20
    if obligations > 0:
        score += 20
    if len(impacted) > 1:
        score += 10
    if not tests_exist:
        score += 10
    if deadline_within_14_days:
        score += 10
    score -= 10  # config/rules patch only

    if score >= 80:
        return score, "Critical"
    if score >= 50:
        return score, "High"
    if score >= 25:
        return score, "Medium"
    return score, "Low"


def map_impact(
    policy_text: str,
    processes: list[dict[str, str]],
    automations: list[dict[str, str]],
) -> ImpactResult:
    domain = detect_domain(policy_text)
    if domain == "unknown":
        for d in DOMAIN_CONFIG:
            trial = extract_matched_keywords(policy_text, d)
            if trial:
                domain = d
                break

    matched_keywords = extract_matched_keywords(policy_text, domain)
    process_by_id = {p["process_id"]: p for p in processes}
    impacted: list[ImpactedAutomation] = []

    for automation in automations:
        if automation.get("status") != "Active":
            continue
        hit, reason = is_automation_impacted(automation, process_by_id, domain, matched_keywords)
        if not hit:
            continue
        patch_files = [f for f in [automation.get("rule_files", ""), automation.get("test_files", "")] if f]
        impacted.append(ImpactedAutomation(
            automation_id=automation["automation_id"],
            name=automation["name"],
            owner=automation["owner"],
            impact_reason=reason,
            risk_level=automation.get("risk_level", "Medium"),
            recommended_patch_files=patch_files,
        ))

    risk_score, risk_level = calculate_risk_score(impacted, processes, domain, automations)
    return ImpactResult(
        case_domain=domain,
        policy_keywords_matched=matched_keywords,
        impacted_automations=impacted,
        risk_score=risk_score,
        risk_level=risk_level,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Map policy change impact to automations.")
    parser.add_argument("--policy", default="sample_data/policy_change_examples/kyc_policy_update.txt")
    parser.add_argument("--processes", default="sample_data/process_inventory.csv")
    parser.add_argument("--automations", default="sample_data/automation_catalog.csv")
    parser.add_argument("--out", default="outputs/impact_result.json")
    args = parser.parse_args()

    result = map_impact(
        read_text(Path(args.policy)),
        read_csv(Path(args.processes)),
        read_csv(Path(args.automations)),
    )
    write_json(Path(args.out), result.to_dict())
    names = [a.name for a in result.impacted_automations]
    print(f"Impact mapped: {len(names)} automations — {', '.join(names) or 'none'}")
    print(f"Risk: {result.risk_level} (score {result.risk_score})")


if __name__ == "__main__":
    main()