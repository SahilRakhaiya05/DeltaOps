"""Verify AgentHack submission assets exist."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "LICENSE",
    "README.md",
    "AGENTS.md",
    "package.json",
    "uipath/maestro/caseplan.json",
    "uipath/solution/DeltaOps/DeltaOpsMaestroCase/caseplan.json",
    "uipath/solution/DeltaOps/DeltaOps.uipx",
    "uipath/solution/DeltaOps/solution-metadata.json",
    "docs/uipath_coding_agents_guide.md",
    "docs/WINNING_SUBMISSION_GUIDE.md",
    "FULL_SYSTEM_DESIGN_PRD.md",
    "docs/devpost_submission_draft.md",
    "docs/demo_script.md",
    "docs/agenthack_submission_checklist.md",
    "docs/AGENTHACK_RESOURCES_MAP.md",
    "docs/NO_LABS_SUBMISSION_GUIDE.md",
    "docs/LABS_IMPORT_PLAYBOOK.md",
    "docs/JUDGING_CRITERIA_ALIGNMENT.md",
    "docs/demo_script_no_labs.md",
    "SUBMIT.md",
    "uipath/labs/import_checklist.json",
    "outputs/labs_import_status.json",
    "docs/architecture.md",
    "docs/maestro_case_implementation_plan.md",
    "docs/coding_agent_evidence.md",
    "docs/UIPATH_OFFICIAL_ALIGNMENT.md",
    "uipath/coded-agents/uipath.json",
    "uipath/action-apps/compliance_review_form.json",
    "uipath/data-fabric/entities/PolicyChangeCase.json",
    "docs/DeltaOps_Presentation.pptx",
    "workflows/maestro_case_export/README.md",
    "workflows/api_workflows/README.md",
    "codex_prompts/START_HERE.md",
    "codex_prompts/CODEX_MASTER.md",
    "codex_prompts/prompts.json",
    "codex_prompts/PATCH_KYC_POLICY.md",
    "codex_prompts/VERIFY_SUBMISSION.md",
    ".codex/instructions.md",
    "scripts/codex_workflow.py",
    "agents/codex_runner/main.py",
]


def test_submission_files_exist() -> None:
    missing = [f for f in REQUIRED_FILES if not (ROOT / f).exists()]
    assert not missing, f"Missing submission files: {missing}"


def test_case_outputs_generated() -> None:
    outputs = ROOT / "outputs"
    for name in [
        "case_state.json",
        "impact_result.json",
        "test_report.json",
        "audit_evidence_pack.md",
        "deployment_status.json",
        "risk_route.json",
    ]:
        assert (outputs / name).exists(), f"Missing output: {name}"