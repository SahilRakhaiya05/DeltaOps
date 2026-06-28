"""Studio caseplan enrichment tests."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASEPLAN = ROOT / "uipath" / "solution" / "DeltaOps" / "DeltaOpsMaestroCase" / "caseplan.json"


def test_caseplan_has_entry_and_exit_rules() -> None:
    caseplan = json.loads(CASEPLAN.read_text(encoding="utf-8"))
    assert caseplan["metadata"]["caseExitRules"]
    intake = next(n for n in caseplan["nodes"] if n["id"] == "Stage_intake")
    rules = intake["data"]["entryConditions"][0]["rules"][0][0]
    assert rules["rule"] == "case-entered"
    assert intake["data"]["exitConditions"]


def test_normalize_studio_url_adds_tenant() -> None:
    from scripts.uipath_cli import normalize_studio_url

    raw = "https://cloud.uipath.com/uipatmqossbo/studio_/designer/abc"
    fixed = normalize_studio_url(raw, {"Organization": "uipatmqossbo", "Tenant": "DefaultTenant"})
    assert "/DefaultTenant/studio_/" in fixed