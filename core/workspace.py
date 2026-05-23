"""Workspace payloads for DeltaOps dashboard — pipeline, domains, activity."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from agents.common.io_utils import read_csv, read_text
from core.domain_registry import DOMAIN_CONFIG, get_domain_config

STAGES: list[dict[str, str]] = [
    {"id": "intake", "name": "Intake", "agent": "Intake Agent"},
    {"id": "understand", "name": "Understand", "agent": "Obligation Agent"},
    {"id": "impact", "name": "Impact", "agent": "Impact Agent"},
    {"id": "plan", "name": "Plan", "agent": "Remediation Agent"},
    {"id": "patch", "name": "Patch", "agent": "Codex / Coding Agent"},
    {"id": "validate", "name": "Validate", "agent": "Validation Agent"},
    {"id": "govern", "name": "Govern", "agent": "Risk Router + HITL"},
    {"id": "deploy", "name": "Deploy", "agent": "Deployment Agent"},
    {"id": "audit", "name": "Audit", "agent": "Audit Agent"},
]

STATUS_STAGE_INDEX: dict[str, int] = {
    "New": 0,
    "IntakeParsed": 1,
    "ObligationsExtracted": 2,
    "ImpactMapped": 3,
    "RemediationPlanned": 4,
    "PatchGenerated": 5,
    "ValidationRunning": 5,
    "ValidationPassed": 6,
    "ValidationFailed": 5,
    "HumanReviewRequired": 7,
    "Approved": 7,
    "Rejected": 7,
    "Escalated": 7,
    "Staged": 8,
    "Deployed": 8,
    "AuditGenerated": 8,
    "Closed": 9,
}

STAGE_HISTORY_MAP: dict[str, str] = {
    "Intake": "intake",
    "Obligations": "understand",
    "Impact": "impact",
    "Remediation": "plan",
    "Patch": "patch",
    "Validation": "validate",
    "Governance": "govern",
    "Deployment": "deploy",
    "Audit": "audit",
    "Closure": "audit",
}


def _stage_index(status: str) -> int:
    return STATUS_STAGE_INDEX.get(status, 0)


def _history_for_stage(case: dict[str, Any], stage_id: str) -> list[dict[str, Any]]:
    entries = []
    for entry in case.get("history", []):
        mapped = STAGE_HISTORY_MAP.get(entry.get("stage", ""))
        if mapped == stage_id:
            entries.append(entry)
    return entries


def _stage_payload(case: dict[str, Any], stage_id: str) -> dict[str, Any]:
    history = _history_for_stage(case, stage_id)
    latest = history[-1] if history else None

    if stage_id == "intake":
        intake = case.get("intake", {})
        return {
            "summary": intake.get("summary"),
            "title": intake.get("title"),
            "owner": intake.get("owner"),
            "deadline": intake.get("deadline"),
            "priority": intake.get("case_priority"),
            "source": case.get("source_type"),
        }
    if stage_id == "understand":
        ob = case.get("obligations", {})
        return {
            "count": len(ob.get("obligations", [])),
            "obligations": ob.get("obligations", [])[:6],
        }
    if stage_id == "impact":
        impact = case.get("impact", {})
        return {
            "risk_score": impact.get("risk_score"),
            "risk_level": impact.get("risk_level"),
            "automations": impact.get("impacted_automations", []),
            "keywords": impact.get("policy_keywords_matched", [])[:8],
        }
    if stage_id == "plan":
        rem = case.get("remediation", {})
        return {
            "type": rem.get("remediation_type"),
            "files": rem.get("files_to_patch", []),
            "validation_plan": rem.get("validation_plan", []),
            "human_review": rem.get("human_review_required"),
        }
    if stage_id == "patch":
        return {
            "files": case.get("remediation", {}).get("files_to_patch", []),
            "summary_preview": (case.get("patch_summary") or "")[:500],
        }
    if stage_id == "validate":
        val = case.get("validation", {})
        return {
            "status": val.get("status"),
            "passed": val.get("passed"),
            "total": val.get("total"),
            "failed": val.get("failed"),
            "scenarios": val.get("scenarios", []),
        }
    if stage_id == "govern":
        route = case.get("risk_route", {})
        return {
            "route": route.get("route"),
            "reason": route.get("reason"),
            "risk_score": route.get("risk_score"),
            "risk_level": route.get("risk_level"),
            "human_task_id": case.get("human_task", {}).get("task_id"),
        }
    if stage_id == "deploy":
        dep = case.get("deployment", {})
        return {
            "status": dep.get("status"),
            "environment": dep.get("environment"),
            "orchestrator_assets": dep.get("orchestrator_assets", []),
            "integrations": dep.get("integrations", {}),
        }
    if stage_id == "audit":
        return {
            "patch_summary": (case.get("patch_summary") or "")[:300],
            "final_status": case.get("status"),
            "approval": case.get("approval", {}),
        }
    return {"latest": latest}


def build_pipeline(case: dict[str, Any]) -> dict[str, Any]:
    active_index = _stage_index(case.get("status", "New"))
    stages = []
    for i, stage in enumerate(STAGES):
        sid = stage["id"]
        history = _history_for_stage(case, sid)
        state = "pending"
        if i < active_index:
            state = "done"
        elif i == active_index:
            state = "active"
        stages.append({
            **stage,
            "index": i,
            "state": state,
            "history": history,
            "payload": _stage_payload(case, sid) if history or i <= active_index else {},
        })
    return {
        "active_index": active_index,
        "status": case.get("status"),
        "stages": stages,
    }


def _domain_automations(root: Path, domain_id: str) -> list[dict[str, str]]:
    catalog = read_csv(root / "sample_data/automation_catalog.csv")
    cfg = get_domain_config(domain_id)
    markers = cfg.get("rule_markers", [])
    bots = []
    for row in catalog:
        rule_files = row.get("rule_files", "")
        if any(m in rule_files for m in markers):
            bots.append(row)
    return bots


def get_domain_detail(domain_id: str, root: Path, cases: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    cfg = get_domain_config(domain_id)
    domain_cases = [c for c in (cases or []) if c.get("domain") == domain_id]
    policy_path = root / cfg["demo_policy"]
    policy_excerpt = ""
    if policy_path.exists():
        lines = read_text(policy_path).strip().splitlines()[:12]
        policy_excerpt = "\n".join(lines)

    return {
        "id": domain_id,
        "display_name": cfg["display_name"],
        "icon": cfg["icon"],
        "description": cfg.get("description", ""),
        "department": cfg.get("department", ""),
        "primary_bot": cfg.get("primary_bot", ""),
        "compliance_label": cfg.get("compliance_label", ""),
        "regulated": cfg["regulated"],
        "customer_facing": cfg["customer_facing"],
        "rules_file": cfg["rules_file"],
        "test_file": cfg["test_file"],
        "demo_policy": cfg["demo_policy"],
        "theme": cfg.get("theme", {}),
        "automations": _domain_automations(root, domain_id),
        "case_count": len(domain_cases),
        "open_cases": sum(1 for c in domain_cases if c.get("status") not in ("Closed", "Rejected")),
        "pending_review": sum(1 for c in domain_cases if c.get("status") == "HumanReviewRequired"),
        "recent_cases": [
            {
                "case_id": c["case_id"],
                "title": c.get("title"),
                "status": c.get("status"),
                "risk_level": c.get("risk_level"),
            }
            for c in sorted(domain_cases, key=lambda x: x.get("updated_at", ""), reverse=True)[:5]
        ],
        "policy_excerpt": policy_excerpt,
    }


def build_case_workspace(case: dict[str, Any], root: Path) -> dict[str, Any]:
    domain_id = case.get("domain", "banking_kyc")
    domain = get_domain_detail(domain_id, root, [case])
    actions: list[dict[str, str]] = []
    status = case.get("status", "")
    if status == "HumanReviewRequired":
        actions.extend([
            {"id": "approve", "label": "Approve Staging", "type": "primary"},
            {"id": "reject", "label": "Reject Patch", "type": "danger"},
            {"id": "escalate", "label": "Escalate to CCO", "type": "ghost"},
        ])
    if status not in ("Closed", "Rejected"):
        actions.append({"id": "codex", "label": "Run Codex Evidence", "type": "accent"})

    return {
        "case": case,
        "domain": domain,
        "pipeline": build_pipeline(case),
        "actions": actions,
    }


def build_activity_feed(cases: list[dict[str, Any]], limit: int = 12) -> list[dict[str, Any]]:
    feed: list[dict[str, Any]] = []
    for case in cases:
        domain_cfg = DOMAIN_CONFIG.get(case.get("domain", ""), {})
        for entry in reversed(case.get("history", [])[-3:]):
            feed.append({
                "case_id": case["case_id"],
                "title": case.get("title"),
                "domain": case.get("domain"),
                "domain_name": domain_cfg.get("display_name", case.get("domain")),
                "domain_icon": domain_cfg.get("icon", "📋"),
                "stage": entry.get("stage"),
                "status": entry.get("status"),
                "message": entry.get("message"),
                "timestamp": entry.get("timestamp"),
            })
    feed.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return feed[:limit]


def domain_breakdown(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    breakdown = []
    for domain_id, cfg in DOMAIN_CONFIG.items():
        domain_cases = [c for c in cases if c.get("domain") == domain_id]
        breakdown.append({
            "id": domain_id,
            "display_name": cfg["display_name"],
            "icon": cfg["icon"],
            "theme": cfg.get("theme", {}),
            "total": len(domain_cases),
            "open": sum(1 for c in domain_cases if c.get("status") not in ("Closed", "Rejected")),
            "pending_review": sum(1 for c in domain_cases if c.get("status") == "HumanReviewRequired"),
        })
    return breakdown