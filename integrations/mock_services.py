"""Mock enterprise integrations for DeltaOps."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def create_jira_ticket(case_id: str, summary: str, risk_level: str) -> dict[str, Any]:
    return {
        "system": "jira",
        "key": f"CHG-{case_id.split('-')[-1]}",
        "summary": summary,
        "priority": risk_level,
        "status": "Ready for staging",
        "url": f"https://jira.example.com/browse/CHG-{case_id.split('-')[-1]}",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def create_servicenow_change(case_id: str, summary: str) -> dict[str, Any]:
    num = case_id.replace("DOP-", "").replace("-", "")
    return {
        "system": "servicenow",
        "number": f"CHG00{num}",
        "short_description": summary,
        "state": "Scheduled",
        "url": f"https://servicenow.example.com/nav_to.do?uri=change_request.do?sys_id={num}",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def notify_slack(channel: str, message: str) -> dict[str, Any]:
    return {
        "system": "slack",
        "channel": channel,
        "message": message,
        "delivered_at": datetime.now(timezone.utc).isoformat(),
        "status": "sent",
    }


def notify_teams(channel: str, message: str) -> dict[str, Any]:
    return {
        "system": "teams",
        "channel": channel,
        "message": message,
        "delivered_at": datetime.now(timezone.utc).isoformat(),
        "status": "sent",
    }


def create_github_pr(case_id: str, files_changed: list[str], branch: str = "codex-kyc-policy-patch") -> dict[str, Any]:
    return {
        "system": "github",
        "repo": "deltaops",
        "branch": branch,
        "pr_number": 42,
        "title": f"[{case_id}] Policy remediation patch",
        "files_changed": files_changed,
        "url": f"https://github.com/example/deltaops/pull/42",
        "status": "open",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def update_orchestrator_assets(assets: dict[str, Any]) -> dict[str, Any]:
    return {
        "system": "orchestrator",
        "folder": "DeltaOps",
        "assets_updated": assets,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "status": "success",
    }