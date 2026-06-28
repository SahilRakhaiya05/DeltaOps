"""AgentHack submission readiness tests."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app

ROOT = Path(__file__).resolve().parents[1]


def test_submission_verify_script_exists() -> None:
    assert (ROOT / "scripts/submission_verify.py").exists()


def test_labs_import_checklist_valid() -> None:
    checklist = json.loads((ROOT / "uipath/labs/import_checklist.json").read_text(encoding="utf-8"))
    assert len(checklist["steps"]) == 10
    assert checklist["labsForm"]


def test_submission_readiness_api() -> None:
    client = TestClient(app)
    res = client.get("/api/submission/readiness")
    assert res.status_code == 200
    data = res.json()
    assert data["track"] == "Track 1: UiPath Maestro Case"
    assert "labs_form" in data
    assert data["prompt_count"] >= 14


def test_agenthack_resources_map_covers_platform() -> None:
    content = (ROOT / "docs/AGENTHACK_RESOURCES_MAP.md").read_text(encoding="utf-8")
    for term in ["Agent Builder", "Maestro Case", "API Workflows", "Coded Agents", "Coding Agents", "Devpost"]:
        assert term in content