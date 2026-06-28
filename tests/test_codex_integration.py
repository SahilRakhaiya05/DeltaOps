"""Codex / coding-agent integration tests."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from agents.codex_runner.workflow import list_prompts, load_manifest
from api.main import app

ROOT = Path(__file__).resolve().parents[1]


def test_prompts_manifest_exists() -> None:
    manifest_path = ROOT / "codex_prompts" / "prompts.json"
    assert manifest_path.exists(), "Run: npm run codex:generate"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["version"]
    assert len(manifest["prompts"]) >= 14


def test_all_prompt_files_exist() -> None:
    for p in list_prompts():
        path = ROOT / p["file"]
        assert path.exists(), f"Missing prompt file: {p['file']}"


def test_domain_prompts_cover_eight_domains() -> None:
    domain_prompts = [p for p in list_prompts() if p.get("domain") and p["id"] != "patch_kyc"]
    domain_ids = {p["domain"] for p in domain_prompts}
    assert len(domain_ids) == 8


def test_codex_master_and_start_here() -> None:
    for name in ["CODEX_MASTER.md", "START_HERE.md", "VERIFY_SUBMISSION.md", "EVIDENCE_CAPTURE.md"]:
        assert (ROOT / "codex_prompts" / name).exists()


def test_api_codex_prompts_endpoint() -> None:
    client = TestClient(app)
    res = client.get("/api/codex/prompts")
    assert res.status_code == 200
    data = res.json()
    assert data["count"] >= 14
    assert all(p["exists"] for p in data["prompts"])


def test_codex_workflow_records_evidence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from agents.codex_runner import workflow as wf

    monkeypatch.setattr(wf, "run_pytest", lambda *a, **k: {"success": True, "stdout": "1 passed", "stderr": "", "command": "pytest"})
    monkeypatch.setattr(wf, "run_validate_solution", lambda: {"success": True, "stdout": "VALID", "stderr": ""})
    monkeypatch.setattr(
        "agents.uipath_cli_agent.main.run_coding_agent_workflow",
        lambda case_id, out: {"steps": [], "pytest": {"success": True}},
    )

    result = wf.run_workflow("DOP-TEST-CODEX", "patch_kyc", tmp_path)
    assert (tmp_path / "codex_workflow.json").exists()
    assert result["pytest_full"]["success"] is True
    assert result["recommended_prompt"] == "codex_prompts/PATCH_KYC_POLICY.md"