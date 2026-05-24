"""DeltaOps API — universal enterprise change-remediation + web dashboard."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agents.audit_agent.main import generate_audit_pack
from agents.common.io_utils import read_csv, read_text, read_yaml
from agents.deployment_agent.main import stage_deployment
from agents.impact_agent.main import map_impact
from agents.intake_agent.main import parse_intake
from agents.obligation_agent.main import extract_obligations
from agents.remediation_agent.main import plan_remediation
from agents.risk_router.main import route_risk
from agents.validation_agent.main import run_validation
from core.case_engine import CaseEngine
from core.case_store import CaseStore
from core.domain_registry import list_domains, DOMAIN_CONFIG, get_domain_config
from core.product_seed import ensure_product_dataset
from core.workspace import (
    build_activity_feed,
    build_case_workspace,
    domain_breakdown,
    get_domain_detail,
)

ROOT = Path(__file__).resolve().parents[1]
store = CaseStore(ROOT / "data")
engine = CaseEngine(store, ROOT)


from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(application: FastAPI):
    ensure_product_dataset(store, engine, ROOT)
    yield


app = FastAPI(
    title="DeltaOps",
    description="Universal enterprise change-remediation system for UiPath Maestro Case",
    version="2.0.0",
    lifespan=lifespan,
)

STATIC = ROOT / "web" / "static"
app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")


class IntakeRequest(BaseModel):
    source_type: str = "api"
    source_name: str = "ComplianceOps"
    raw_text: str
    received_at: str | None = None


class CreateCaseRequest(BaseModel):
    source_type: str = "api"
    source_name: str = "ComplianceOps"
    raw_text: str
    domain_id: str | None = None


class ApproveRequest(BaseModel):
    decision: str = Field(..., pattern="^(Approved|Rejected|Escalated)$")
    reviewer: str = "Compliance Lead"
    comments: str = ""


class ImpactRequest(BaseModel):
    raw_text: str


class ValidateRequest(BaseModel):
    rules_path: str = "rules/kyc_policy.yaml"


class RiskRouteRequest(BaseModel):
    impact: dict[str, Any]
    test_result: dict[str, Any]


SPA_ROUTES = frozenset({
    "overview", "cases", "domains", "intake", "agents", "platform",
    "workspace", "home", "codex",
})


@app.get("/")
def home() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/favicon.ico")
def favicon() -> FileResponse:
    icon = STATIC / "favicon.svg"
    if icon.exists():
        return FileResponse(icon, media_type="image/svg+xml")
    raise HTTPException(404, "favicon not found")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "DeltaOps", "version": "2.0.0"}


@app.get("/api/uipath/data-fabric/entities")
def data_fabric_entities() -> dict[str, Any]:
    """Return Data Fabric entity schemas for Maestro Case entity mapping."""
    entities_dir = ROOT / "uipath" / "data-fabric" / "entities"
    entities: dict[str, Any] = {}
    for path in sorted(entities_dir.glob("*.json")):
        entities[path.stem] = json.loads(path.read_text(encoding="utf-8"))
    return entities


@app.get("/api/uipath/caseplan")
def get_caseplan() -> dict[str, Any]:
    """Return Maestro Case plan for dashboard and Cloud import."""
    return json.loads((ROOT / "uipath/maestro/caseplan.json").read_text(encoding="utf-8"))


@app.get("/api/codex/prompts")
def codex_prompts() -> dict[str, Any]:
    """Return Codex prompt catalog for dashboard and demo."""
    from agents.codex_runner.workflow import load_manifest

    manifest = load_manifest()
    prompts_dir = ROOT / "codex_prompts"
    enriched = []
    for p in manifest.get("prompts", []):
        path = ROOT / p.get("file", "")
        enriched.append({
            **p,
            "exists": path.exists(),
            "preview": path.read_text(encoding="utf-8")[:400] if path.exists() else "",
        })
    return {
        "version": manifest.get("version"),
        "master": manifest.get("master"),
        "start": manifest.get("start"),
        "prompts": enriched,
        "count": len(enriched),
    }


@app.get("/api/submission/readiness")
def submission_readiness() -> dict[str, Any]:
    """AgentHack submission readiness status."""
    path = ROOT / "outputs" / "submission_readiness.json"
    labs = ROOT / "outputs" / "labs_import_status.json"
    payload: dict[str, Any] = {
        "track": "Track 1: UiPath Maestro Case",
        "devpost_resources": "https://uipath-agenthack.devpost.com/resources",
        "labs_form": "https://forms.office.com/e/uZBc5TezXA",
        "submit_guide": "SUBMIT.md",
        "no_labs_guide": "docs/NO_LABS_SUBMISSION_GUIDE.md",
        "labs_playbook": "docs/LABS_IMPORT_PLAYBOOK.md",
        "verify_command": "npm run submission:verify",
    }
    if path.exists():
        payload.update(json.loads(path.read_text(encoding="utf-8")))
    if labs.exists():
        payload["labs_import"] = json.loads(labs.read_text(encoding="utf-8"))
    payload["tests"] = (ROOT / "tests").exists()
    payload["prompt_count"] = len(
        json.loads((ROOT / "codex_prompts" / "prompts.json").read_text(encoding="utf-8")).get("prompts", [])
    ) if (ROOT / "codex_prompts" / "prompts.json").exists() else 0
    return payload


@app.post("/api/codex/workflow")
def codex_workflow_endpoint(case_id: str = "DOP-2026-001", prompt_id: str | None = None) -> dict[str, Any]:
    """Run Codex evidence workflow (pytest + solution validate + CLI check)."""
    from agents.codex_runner.workflow import run_workflow

    result = run_workflow(case_id, prompt_id)
    return {
        "case_id": case_id,
        "prompt_id": prompt_id,
        "pytest_passed": result["pytest_full"]["success"],
        "solution_valid": result["solution_validate"]["success"],
        "evidence_path": f"outputs/{case_id}/codex_workflow.json",
        "recommended_prompt": result.get("recommended_prompt"),
    }


@app.get("/api/uipath/cli-status")
def uipath_cli_status() -> dict:
    """Return live UiPath CLI status (refreshes on each request)."""
    from scripts.uipath_cli import fetch_cli_status

    return fetch_cli_status(write_cache=ROOT / "outputs" / "uipath_cli_status.json")


@app.get("/api/uipath/cloud-readiness")
def uipath_cloud_readiness() -> dict[str, Any]:
    """UiPath Cloud + Studio Web readiness checklist."""
    from scripts.cloud_readiness import build_report

    report = build_report()
    out = ROOT / "outputs" / "cloud_readiness.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


@app.get("/api/uipath/studio")
def uipath_studio_links() -> dict[str, Any]:
    """Studio Web designer URLs for Maestro Case editor."""
    path = ROOT / "outputs" / "studio_designer.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {
        "success": False,
        "message": "Run: npm run studio:upload",
        "command": "npm run studio:upload",
    }


@app.post("/api/uipath/studio/upload")
def uipath_studio_upload(force: bool = False) -> dict[str, Any]:
    """Upload solution to Studio Web and return designer URL."""
    from scripts.studio_upload import upload_solution

    try:
        return upload_solution(force=force)
    except RuntimeError as exc:
        raise HTTPException(400, str(exc)) from exc


# ── Dashboard & Case Management ──────────────────────────────────────────

@app.get("/api/dashboard/stats")
def dashboard_stats() -> dict[str, int]:
    return store.dashboard_stats()


@app.get("/api/dashboard/activity")
def dashboard_activity() -> list[dict[str, Any]]:
    return build_activity_feed(store.list_all())


@app.get("/api/dashboard/domain-breakdown")
def dashboard_domain_breakdown() -> list[dict[str, Any]]:
    return domain_breakdown(store.list_all())


@app.get("/api/product/status")
def product_status() -> dict[str, Any]:
    """Production readiness — domain coverage and case distribution."""
    cases = store.list_all()
    stats = store.dashboard_stats()
    breakdown = domain_breakdown(cases)
    return {
        "product": "DeltaOps",
        "domains_total": len(DOMAIN_CONFIG),
        "domains_active": sum(1 for b in breakdown if b["total"] > 0),
        "cases_total": stats["total_cases"],
        "open_cases": stats["open_cases"],
        "pending_review": stats["high_risk_pending"],
        "domain_breakdown": breakdown,
        "orchestrator_connected": _orchestrator_connected(),
        "orchestrator_source": _orchestrator_label(),
    }


def _orchestrator_connected() -> bool:
    from scripts.uipath_cli import is_logged_in, run_uip_cmd

    login = run_uip_cmd(["login", "status"])
    return login.get("available") and is_logged_in(login.get("stdout", ""))


def _orchestrator_label() -> str:
    from scripts.uipath_cli import parse_login_payload, run_uip_cmd

    login = run_uip_cmd(["login", "status"])
    data = parse_login_payload(login.get("stdout", ""))
    if data.get("Status") == "Logged in":
        org = data.get("Organization") or "Automation Cloud"
        tenant = data.get("Tenant") or "DefaultTenant"
        return f"{org} / {tenant}"
    return "Local mode — run uip login"


@app.get("/api/cases")
def list_cases() -> list[dict[str, Any]]:
    return [
        {
            "case_id": c["case_id"],
            "title": c.get("title"),
            "domain": c.get("domain"),
            "risk_level": c.get("risk_level"),
            "risk_score": c.get("risk_score"),
            "status": c.get("status"),
            "owner": c.get("owner"),
            "deadline": c.get("deadline"),
            "updated_at": c.get("updated_at"),
        }
        for c in store.list_all()
    ]


@app.get("/api/cases/{case_id}")
def get_case(case_id: str) -> dict[str, Any]:
    case = store.get(case_id)
    if not case:
        raise HTTPException(404, f"Case {case_id} not found")
    return case


@app.get("/api/cases/{case_id}/workspace")
def get_case_workspace(case_id: str) -> dict[str, Any]:
    case = store.get(case_id)
    if not case:
        raise HTTPException(404, f"Case {case_id} not found")
    return build_case_workspace(case, ROOT)


@app.post("/api/cases")
def create_case(req: CreateCaseRequest) -> dict[str, Any]:
    raw_text = req.raw_text
    if req.domain_id and req.domain_id in DOMAIN_CONFIG:
        if f"domain: {req.domain_id}" not in raw_text.lower():
            raw_text = f"Domain: {req.domain_id}\n\n{raw_text}"
    return engine.create_case(raw_text, req.source_type, req.source_name)


@app.post("/api/cases/{case_id}/approve")
def approve_case(case_id: str, req: ApproveRequest) -> dict[str, Any]:
    try:
        return engine.approve_case(case_id, req.decision, req.reviewer, req.comments)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e


@app.get("/api/domains")
def get_domains() -> list[dict]:
    """List all universal policy domains."""
    return list_domains()


@app.get("/api/domains/{domain_id}/policy")
def get_domain_policy(domain_id: str) -> dict[str, str]:
    cfg = DOMAIN_CONFIG.get(domain_id)
    if not cfg:
        raise HTTPException(404, f"Domain {domain_id} not found")
    path = ROOT / cfg["demo_policy"]
    return {"domain": domain_id, "display_name": cfg["display_name"], "policy_text": path.read_text(encoding="utf-8")}


@app.get("/api/domains/{domain_id}/detail")
def get_domain_detail_endpoint(domain_id: str) -> dict[str, Any]:
    if domain_id not in DOMAIN_CONFIG:
        raise HTTPException(404, f"Domain {domain_id} not found")
    return get_domain_detail(domain_id, ROOT, store.list_all())


@app.post("/api/domains/{domain_id}/process")
def process_domain_change(domain_id: str) -> dict[str, Any]:
    """Process a new policy change for the given domain through the full lifecycle."""
    if domain_id not in DOMAIN_CONFIG:
        raise HTTPException(404, f"Domain {domain_id} not found")
    cfg = DOMAIN_CONFIG[domain_id]
    policy = read_text(ROOT / cfg["demo_policy"])
    owner = cfg.get("department", "ComplianceOps").split()[0] + "Ops"
    case = engine.create_case(policy, "api", owner)
    return {
        "case_id": case["case_id"],
        "status": case["status"],
        "domain": domain_id,
        "display_name": cfg["display_name"],
        "workspace_url": f"/api/cases/{case['case_id']}/workspace",
    }


@app.post("/api/domains/{domain_id}/run")
def run_domain_legacy(domain_id: str) -> dict[str, Any]:
    """Legacy alias for process_domain_change."""
    return process_domain_change(domain_id)


@app.post("/api/universal/process-all")
def process_all_domains() -> dict[str, Any]:
    """Process pending policy changes across all domains."""
    from agents.universal_runner.main import process_all_domains as _process_all
    return {"results": _process_all(store=store)}


@app.post("/api/universal/run-all")
def run_all_domains_legacy() -> dict[str, Any]:
    """Legacy alias for process_all_domains."""
    return process_all_domains()


@app.get("/api/sample-policies")
def sample_policies() -> dict[str, str]:
    samples_dir = ROOT / "sample_data" / "policy_change_examples"
    return {
        p.stem: p.read_text(encoding="utf-8")
        for p in sorted(samples_dir.glob("*.txt"))
    }


# ── Agent Endpoints (API Workflows bridge) ───────────────────────────────

@app.post("/intake")
def intake(req: IntakeRequest) -> dict[str, Any]:
    return parse_intake(req.model_dump())


@app.post("/obligations")
def obligations(req: IntakeRequest) -> dict[str, Any]:
    return extract_obligations(req.raw_text)


@app.post("/impact")
def impact(req: ImpactRequest) -> dict[str, Any]:
    processes = read_csv(ROOT / "sample_data/process_inventory.csv")
    automations = read_csv(ROOT / "sample_data/automation_catalog.csv")
    return map_impact(req.raw_text, processes, automations).to_dict()


@app.post("/remediation")
def remediation(impact_result: dict[str, Any]) -> dict[str, Any]:
    return plan_remediation(impact_result)


@app.post("/validate")
def validate(req: ValidateRequest) -> dict[str, Any]:
    rules = read_yaml(ROOT / req.rules_path)
    return run_validation(rules).to_dict()


@app.post("/risk-route")
def risk_route(req: RiskRouteRequest) -> dict[str, Any]:
    return route_risk(req.impact, req.test_result)


@app.post("/deploy")
def deploy(risk_route: dict[str, Any], approval: str = "Approved") -> dict[str, Any]:
    return stage_deployment(str(ROOT / "rules/kyc_policy.yaml"), risk_route, approval)


@app.post("/audit-pack")
def audit_pack(
    policy_text: str,
    impact_result: dict[str, Any],
    test_report: dict[str, Any],
    patch_summary: str = "",
    approval_decision: str | None = None,
) -> dict[str, str]:
    content = generate_audit_pack(
        policy_text, impact_result, test_report, patch_summary, approval_decision
    )
    out = ROOT / "outputs" / "audit_evidence_pack.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")
    return {"path": str(out), "preview": content[:600]}


@app.post("/run-case")
def run_case_endpoint(req: CreateCaseRequest) -> dict[str, Any]:
    return engine.create_case(req.raw_text, req.source_type, req.source_name)


@app.get("/{spa_path:path}")
def spa_fallback(spa_path: str) -> FileResponse:
    """Serve the SPA for client-side routes (avoids raw JSON 404 in the browser)."""
    if spa_path.startswith("api/") or spa_path.startswith("static/"):
        raise HTTPException(404, "Not Found")
    index = STATIC / "index.html"
    if not index.exists():
        raise HTTPException(404, "UI not found")
    return FileResponse(index)


