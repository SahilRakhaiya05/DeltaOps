"""Verify UiPath official platform alignment artifacts."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODED_AGENTS_SRC = ROOT / "uipath" / "coded-agents" / "src"
if str(CODED_AGENTS_SRC) not in sys.path:
    sys.path.insert(0, str(CODED_AGENTS_SRC))


def test_caseplan_has_cmmn_and_secondary_stages() -> None:
    caseplan = json.loads((ROOT / "uipath/maestro/caseplan.json").read_text(encoding="utf-8"))
    assert len(caseplan["stages"]) == 9
    assert len(caseplan["secondaryStages"]) == 3
    secondary_ids = {s["id"] for s in caseplan["secondaryStages"]}
    assert "validation_rework" in secondary_ids
    assert "rejected_closure" in secondary_ids
    assert "escalated_review" in secondary_ids

    rules = caseplan["cmmnRules"]
    assert any(r["name"] == "human_review_high_risk" for r in rules)
    assert any(r["when"] == "CaseSlaBreached" for r in rules)

    govern = next(s for s in caseplan["stages"] if s["id"] == "govern")
    task_types = {t["type"] for t in govern["tasks"]}
    assert "HumanAction" in task_types
    assert "AIAgent" in task_types


def test_data_fabric_entities_complete() -> None:
    entities_dir = ROOT / "uipath/data-fabric/entities"
    expected = {"PolicyChangeCase", "Obligation", "AffectedAutomation", "PatchArtifact", "TestRun"}
    found = {p.stem for p in entities_dir.glob("*.json")}
    assert expected == found

    case_entity = json.loads((entities_dir / "PolicyChangeCase.json").read_text(encoding="utf-8"))
    rel_names = {r["target"] for r in case_entity["relationships"]}
    assert rel_names == expected - {"PolicyChangeCase"}


def test_action_app_form_has_decisions() -> None:
    form = json.loads(
        (ROOT / "uipath/action-apps/compliance_review_form.json").read_text(encoding="utf-8")
    )
    decisions = {a["decision"] for a in form["actions"]}
    assert decisions == {"Approved", "Rejected", "Escalated"}
    assert form["taskType"] == "HumanAction"


def test_coded_agents_entrypoints() -> None:
    config = json.loads((ROOT / "uipath/coded-agents/uipath.json").read_text(encoding="utf-8"))
    names = {e["name"] for e in config["entryPoints"]}
    assert names == {"impact_agent", "validation_agent"}

    from deltaops_coded_agents.impact_agent import run as impact_run
    from deltaops_coded_agents.validation_agent import run as validate_run

    policy = (ROOT / "sample_data/policy_change_examples/kyc_policy_update.txt").read_text(encoding="utf-8")
    impact = impact_run(policy)
    assert "risk_score" in impact
    assert "impacted_automations" in impact

    validation = validate_run("rules/kyc_policy.yaml")
    assert validation["status"] in {"Passed", "Failed"}