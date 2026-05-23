"""Full case lifecycle engine with PRD state machine and audit history."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from uuid import uuid4

from agents.audit_agent.main import generate_audit_pack
from agents.intake_agent.main import parse_intake
from agents.obligation_agent.main import extract_obligations
from agents.remediation_agent.main import plan_remediation
from agents.risk_router.main import route_risk
from agents.validation_agent.main import run_validation_for_domain
from core.case_store import CaseStore
from core.domain_registry import get_domain_config
from agents.common.io_utils import read_csv, read_yaml, write_json, write_text
from agents.impact_agent.main import map_impact
from integrations.mock_services import (
    create_github_pr,
    create_jira_ticket,
    create_servicenow_change,
    notify_slack,
    notify_teams,
    update_orchestrator_assets,
)

ROOT = Path(__file__).resolve().parents[1]


class CaseEngine:
    """Orchestrates the complete 9-stage DeltaOps case lifecycle."""

    def __init__(self, store: CaseStore | None = None, root: Path = ROOT) -> None:
        self.root = root
        self.store = store or CaseStore(root / "data")

    def _log(self, case: dict[str, Any], stage: str, message: str, status: str) -> None:
        case.setdefault("history", []).append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "stage": stage,
            "status": status,
            "message": message,
        })
        case["status"] = status

    def _run_stage(
        self,
        case: dict[str, Any],
        stage: str,
        fn: Callable[[], dict[str, Any] | None],
        *,
        fail_status: str = "Failed",
    ) -> dict[str, Any] | None:
        """Run a pipeline stage; on failure log and persist case."""
        try:
            return fn()
        except Exception as exc:
            self._log(case, stage, f"Failed: {exc}", fail_status)
            case["last_error"] = {"stage": stage, "message": str(exc)}
            self.store.save(case)
            return None

    def create_case(
        self,
        raw_text: str,
        source_type: str = "api",
        source_name: str = "ComplianceOps",
        case_id: str | None = None,
    ) -> dict[str, Any]:
        case_id = case_id or f"DOP-2026-{uuid4().hex[:4].upper()}"
        case = {
            "case_id": case_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "status": "New",
            "raw_policy_text": raw_text,
            "source_type": source_type,
            "source_name": source_name,
            "retry_count": 0,
            "history": [],
        }
        self._log(case, "Intake", "Case created", "New")
        return self.process_case(case)

    def process_case(self, case: dict[str, Any], approval: str | None = None, resume: bool = False) -> dict[str, Any]:
        """Run case through all stages until terminal state."""
        if resume and case.get("status") == "HumanReviewRequired":
            return self._complete_after_review(case, approval)

        raw_text = case["raw_policy_text"]
        out_dir = self.root / "outputs" / case["case_id"]
        out_dir.mkdir(parents=True, exist_ok=True)

        # Stage 1: Intake
        def stage_intake() -> dict[str, Any] | None:
            intake = parse_intake({
                "source_type": case.get("source_type", "api"),
                "source_name": case.get("source_name", "ComplianceOps"),
                "raw_text": raw_text,
                "received_at": datetime.now(timezone.utc).isoformat(),
            })
            intake["case_id"] = case["case_id"]
            case["intake"] = intake
            case["title"] = intake["title"]
            case["domain"] = intake["domain"]
            case["deadline"] = intake.get("deadline")
            case["owner"] = intake.get("owner", "ComplianceOps")
            self._log(case, "Intake", f"Parsed: {intake['title']}", "IntakeParsed")
            write_json(out_dir / "intake_result.json", intake)
            return case

        if self._run_stage(case, "Intake", stage_intake, fail_status="Failed") is None:
            return case

        if case.get("domain") == "unknown":
            self._log(
                case,
                "Intake",
                "Could not detect policy domain — pick one on Submit change or add 'Domain: <id>'",
                "Failed",
            )
            case["last_error"] = {
                "stage": "Intake",
                "message": "Unknown domain. Supported domains: banking_kyc, banking_credit, procurement, hr, tax_gst, insurance_claims, healthcare_prior_auth, security_access",
            }
            self.store.save(case)
            return case

        # Stage 2: Obligations
        def stage_obligations() -> dict[str, Any] | None:
            obligations = extract_obligations(raw_text)
            case["obligations"] = obligations
            if not obligations["obligations"]:
                self._log(case, "Obligations", "No obligations found", "AuditGenerated")
                self._log(case, "Closure", "Closed as informational", "Closed")
                self.store.save(case)
                return None
            self._log(case, "Obligations", f"{len(obligations['obligations'])} obligations extracted", "ObligationsExtracted")
            write_json(out_dir / "obligations.json", obligations)
            return case

        if self._run_stage(case, "Obligations", stage_obligations, fail_status="Failed") is None:
            return case
        if case.get("status") == "Closed":
            return case

        # Stage 3: Impact
        def stage_impact() -> dict[str, Any] | None:
            processes = read_csv(self.root / "sample_data/process_inventory.csv")
            automations = read_csv(self.root / "sample_data/automation_catalog.csv")
            impact = map_impact(raw_text, processes, automations).to_dict()
            case["impact"] = impact
            case["risk_score"] = impact["risk_score"]
            case["risk_level"] = impact["risk_level"]
            write_json(out_dir / "impact_result.json", impact)
            if not impact["impacted_automations"]:
                self._log(case, "Impact", "No impacted automations", "AuditGenerated")
                self._log(case, "Closure", "Closed — no impact", "Closed")
                self.store.save(case)
                return None
            self._log(case, "Impact", f"{len(impact['impacted_automations'])} automations impacted", "ImpactMapped")
            return case

        if self._run_stage(case, "Impact", stage_impact, fail_status="Failed") is None:
            return case
        if case.get("status") == "Closed":
            return case

        # Stage 4: Remediation
        def stage_remediation() -> dict[str, Any] | None:
            remediation = plan_remediation(case["impact"])
            case["remediation"] = remediation
            self._log(case, "Remediation", remediation["remediation_type"], "RemediationPlanned")
            write_json(out_dir / "remediation_plan.json", remediation)
            return case

        if self._run_stage(case, "Remediation", stage_remediation, fail_status="Failed") is None:
            return case

        # Stage 5: Patch
        def stage_patch() -> dict[str, Any] | None:
            domain_cfg = get_domain_config(case["domain"])
            patch_summary = self._generate_patch_summary(case, domain_cfg, out_dir)
            case["patch_summary"] = patch_summary
            self._log(case, "Patch", "Coding agent patch applied", "PatchGenerated")
            write_text(out_dir / "codex_patch_summary.md", patch_summary)
            return case

        if self._run_stage(case, "Patch", stage_patch, fail_status="Failed") is None:
            return case

        # Stage 6: Validation
        def stage_validation() -> dict[str, Any] | None:
            domain_cfg = get_domain_config(case["domain"])
            rules_path = self.root / domain_cfg["rules_file"]
            read_yaml(rules_path)
            self._log(case, "Validation", "Running regression tests", "ValidationRunning")
            validation = run_validation_for_domain(case["domain"], rules_path, str(out_dir / "test_report.json"))
            case["validation"] = validation.to_dict()
            write_json(out_dir / "test_report.json", validation.to_dict())

            if validation.status != "Passed":
                case["retry_count"] = case.get("retry_count", 0) + 1
                if case["retry_count"] >= 2:
                    self._log(case, "Validation", "Max retries exceeded", "Escalated")
                    self.store.save(case)
                    return None
                self._log(case, "Validation", f"Failed — retry {case['retry_count']}", "ValidationFailed")
                self.store.save(case)
                return None

            self._log(case, "Validation", f"{validation.passed}/{validation.total} passed", "ValidationPassed")
            return case

        if self._run_stage(case, "Validation", stage_validation, fail_status="ValidationFailed") is None:
            return case
        if case.get("status") in ("ValidationFailed", "Escalated"):
            return case

        validation = case["validation"]

        # Stage 7: Risk routing
        def stage_risk() -> dict[str, Any] | None:
            risk = route_risk(case["impact"], validation, domain=case["domain"])
            case["risk_route"] = risk
            write_json(out_dir / "risk_route.json", risk)
            return case

        if self._run_stage(case, "Governance", stage_risk, fail_status="Failed") is None:
            return case

        risk = case["risk_route"]
        needs_review = risk["route"] in ("human_review_required", "escalate")
        if needs_review and not approval:
            self._log(case, "Governance", risk["reason"], "HumanReviewRequired")
            case["human_task"] = self._build_human_task(case)
            return self.store.save(case)

        if approval == "Rejected":
            case["approval_record"] = self._approval_record(approval, "Rejected by reviewer")
            self._log(case, "Governance", "Patch rejected", "Rejected")
            return self.store.save(case)

        if approval:
            case["approval_record"] = self._approval_record(approval, "Approved for staging deployment")

        # Stage 8: Deployment
        def stage_deploy() -> dict[str, Any] | None:
            domain_cfg = get_domain_config(case["domain"])
            rules = read_yaml(self.root / domain_cfg["rules_file"])
            deployment = self._deploy(case, rules, risk, out_dir)
            case["deployment"] = deployment
            if deployment["status"] != "Staged":
                self._log(case, "Deployment", deployment.get("message", "Blocked"), "HumanReviewRequired")
                self.store.save(case)
                return None
            self._log(case, "Deployment", "Staged successfully", "Staged")
            write_json(out_dir / "deployment_status.json", deployment)
            return case

        if self._run_stage(case, "Deployment", stage_deploy, fail_status="StageFailed") is None:
            return case
        if case.get("status") == "HumanReviewRequired":
            return case

        deployment = case["deployment"]

        # Stage 9: Audit
        def stage_audit() -> dict[str, Any] | None:
            audit = generate_audit_pack(
                raw_text,
                case["impact"],
                validation,
                patch_summary=case.get("patch_summary", ""),
                approval_decision=case.get("approval_record", {}).get("decision", "Auto-staged"),
                deployment_status=json.dumps(deployment, indent=2),
            )
            write_text(out_dir / "audit_evidence_pack.md", audit)
            case["audit_pack"] = str(out_dir / "audit_evidence_pack.md")
            self._log(case, "Audit", "Evidence pack generated", "AuditGenerated")
            self._log(case, "Closure", "Case closed successfully", "Closed")
            case["artifacts"] = {f.stem: str(f) for f in out_dir.iterdir() if f.is_file()}
            return case

        if self._run_stage(case, "Audit", stage_audit, fail_status="Failed") is None:
            return case

        return self.store.save(case)

    def approve_case(self, case_id: str, decision: str, reviewer: str = "Compliance Lead", comments: str = "") -> dict[str, Any]:
        case = self.store.get(case_id)
        if not case:
            raise ValueError(f"Case {case_id} not found")
        if case.get("status") != "HumanReviewRequired":
            raise ValueError(f"Case {case_id} is not awaiting review (status: {case.get('status')})")
        case["approval_record"] = {
            "approval_id": f"APR-{case_id.split('-')[-1]}",
            "reviewer": reviewer,
            "decision": decision,
            "comments": comments or f"{decision} by {reviewer}",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        if decision == "Approved":
            return self._complete_after_review(case, "Approved")
        if decision == "Escalated":
            self._log(case, "Governance", comments or "Escalated to compliance board", "Escalated")
            return self.store.save(case)
        self._log(case, "Governance", comments or "Rejected", "Rejected")
        case["status"] = "Rejected"
        return self.store.save(case)

    def _complete_after_review(self, case: dict[str, Any], approval: str) -> dict[str, Any]:
        """Continue case from HumanReviewRequired through deployment and audit."""
        out_dir = self.root / "outputs" / case["case_id"]
        domain_cfg = get_domain_config(case["domain"])
        rules = read_yaml(self.root / domain_cfg["rules_file"])
        risk = case.get("risk_route", {})
        validation = case.get("validation", {})

        if approval == "Rejected":
            self._log(case, "Governance", "Patch rejected", "Rejected")
            return self.store.save(case)

        case.setdefault("approval_record", self._approval_record("Approved", "Approved for staging"))

        try:
            deployment = self._deploy(case, rules, risk, out_dir)
        except Exception as exc:
            self._log(case, "Deployment", f"Failed: {exc}", "StageFailed")
            case["last_error"] = {"stage": "Deployment", "message": str(exc)}
            return self.store.save(case)

        case["deployment"] = deployment
        if deployment["status"] != "Staged":
            self._log(case, "Deployment", deployment.get("message", "Blocked"), "HumanReviewRequired")
            return self.store.save(case)

        self._log(case, "Deployment", "Staged after approval", "Staged")
        write_json(out_dir / "deployment_status.json", deployment)

        try:
            audit = generate_audit_pack(
                case["raw_policy_text"],
                case.get("impact", {}),
                validation,
                patch_summary=case.get("patch_summary", ""),
                approval_decision=case["approval_record"]["decision"],
                deployment_status=json.dumps(deployment, indent=2),
            )
            write_text(out_dir / "audit_evidence_pack.md", audit)
        except Exception as exc:
            self._log(case, "Audit", f"Failed: {exc}", "Failed")
            case["last_error"] = {"stage": "Audit", "message": str(exc)}
            return self.store.save(case)

        case["audit_pack"] = str(out_dir / "audit_evidence_pack.md")
        self._log(case, "Audit", "Evidence pack generated", "AuditGenerated")
        self._log(case, "Closure", "Case closed after approval", "Closed")
        case["artifacts"] = {f.stem: str(f) for f in out_dir.iterdir() if f.is_file()}
        return self.store.save(case)

    def _generate_patch_summary(self, case: dict, domain_cfg: dict, out_dir: Path) -> str:
        files = case.get("remediation", {}).get("files_to_patch", [])
        return "\n".join([
            f"# Patch Summary — {case['case_id']}",
            "",
            f"**Domain:** {case['domain']}",
            f"**Coding agent:** Codex / Grok Build",
            f"**Date:** {datetime.now(timezone.utc).date().isoformat()}",
            "",
            "## Files changed",
            "",
            *[f"- `{f}`" for f in files],
            "",
            "## Validation",
            "",
            f"- Rules: `{domain_cfg['rules_file']}`",
            f"- Tests: `{domain_cfg['test_file']}`",
            "- Command: `python -m pytest -q`",
            "",
            "## UiPath CLI",
            "",
            "Use `uip skills install --agent codex --local` when CLI credentials available.",
        ])

    def _deploy(self, case: dict, rules: dict, risk: dict, out_dir: Path) -> dict[str, Any]:
        from agents.deployment_agent.main import stage_deployment

        approval = case.get("approval_record", {}).get("decision")
        base = stage_deployment(
            str(self.root / get_domain_config(case["domain"])["rules_file"]),
            risk,
            approval_decision=approval,
        )
        if base["status"] != "Staged":
            return base

        threshold = rules.get("enhanced_kyc", {}).get("monthly_volume_threshold", 0)
        version = rules.get("version", "1.0.0")
        assets = {
            "KYC_RULE_VERSION": version,
            "KYC_MONTHLY_VOLUME_THRESHOLD_INR": threshold,
            "DeltaOps.Environment": "Staging",
            "DeltaOps.DeploymentMode": "mock",
            "DeltaOps.RiskThresholds": json.dumps({"high": 50, "critical": 80}),
        }
        base["orchestrator"] = update_orchestrator_assets(assets)
        base["integrations"] = {
            "jira": create_jira_ticket(case["case_id"], case["title"], case.get("risk_level", "Medium")),
            "servicenow": create_servicenow_change(case["case_id"], case["title"]),
            "slack": notify_slack("#compliance-ops", f"Case {case['case_id']} staged: {case['title']}"),
            "teams": notify_teams("OnboardingOps", f"DeltaOps: {case['title']} ready in staging"),
            "github_pr": create_github_pr(
                case["case_id"],
                case.get("remediation", {}).get("files_to_patch", []),
            ),
        }
        base["release_note"] = f"Staged {case['domain']} policy v{version} for case {case['case_id']}"
        write_json(out_dir / "release_note.json", {"note": base["release_note"], "version": version})
        return base

    def _build_human_task(self, case: dict) -> dict[str, Any]:
        return {
            "task_id": f"HT-{case['case_id']}",
            "reviewer_role": "Compliance Lead",
            "fields": {
                "policy_summary": case.get("intake", {}).get("summary", ""),
                "obligations": case.get("obligations", {}).get("obligations", []),
                "impacted_automations": case.get("impact", {}).get("impacted_automations", []),
                "files_changed": case.get("remediation", {}).get("files_to_patch", []),
                "test_result": case.get("validation", {}),
                "risk_score": case.get("risk_score"),
                "risk_reason": case.get("risk_route", {}).get("reason", ""),
            },
            "actions": ["Approve staging", "Reject patch", "Escalate"],
        }

    def _approval_record(self, decision: str, comments: str) -> dict[str, Any]:
        return {
            "approval_id": f"APR-{uuid4().hex[:6].upper()}",
            "reviewer": "Compliance Lead",
            "decision": decision,
            "comments": comments,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }