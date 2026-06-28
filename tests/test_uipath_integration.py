"""UiPath CLI integration and solution structure tests."""

import json
from pathlib import Path

from agents.uipath_cli_agent.main import run_coding_agent_workflow, run_uip

ROOT = Path(__file__).resolve().parents[1]


def test_solution_structure_valid() -> None:
    import subprocess
    result = subprocess.run(["python", "scripts/validate_solution.py"], capture_output=True, text=True, cwd=ROOT)
    assert result.returncode == 0, result.stdout + result.stderr


def test_caseplan_has_nine_stages() -> None:
    caseplan = json.loads((ROOT / "uipath/maestro/caseplan.json").read_text(encoding="utf-8"))
    assert len(caseplan["stages"]) == 9
    stage_ids = [s["id"] for s in caseplan["stages"]]
    assert "patch" in stage_ids
    assert "govern" in stage_ids


def test_studio_caseplan_matches_reference_stages() -> None:
    studio_path = ROOT / "uipath/solution/DeltaOps/DeltaOpsMaestroCase/caseplan.json"
    reference = json.loads((ROOT / "uipath/maestro/caseplan.json").read_text(encoding="utf-8"))
    studio = json.loads(studio_path.read_text(encoding="utf-8"))
    assert studio["version"] == "23.0.0"
    assert studio["metadata"]["caseIdentifier"] == "DOP"
    primary = [n for n in studio["nodes"] if n["type"] == "case-management:Stage"]
    secondary = [n for n in studio["nodes"] if n["type"] == "case-management:ExceptionStage"]
    assert len(primary) == len(reference["stages"]) == 9
    assert len(secondary) == len(reference["secondaryStages"]) == 3


def test_studio_caseplan_skeleton_validates() -> None:
    import subprocess

    result = subprocess.run(
        ["python", "scripts/sync_studio_caseplan.py"],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_agents_md_exists() -> None:
    content = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "uip skills install" in content
    assert "uipath-maestro-case" in content


def test_coding_agent_workflow_records(tmp_path: Path) -> None:
    result = run_coding_agent_workflow("DOP-TEST-CLI", tmp_path)
    assert "steps" in result
    assert "pytest" in result
    assert (tmp_path / "uipath_coding_agent_workflow.json").exists()
    assert (tmp_path / "uipath_coding_agent_workflow.md").exists()


def test_run_uip_handles_missing_cli() -> None:
    result = run_uip(["--version"])
    assert "command" in result