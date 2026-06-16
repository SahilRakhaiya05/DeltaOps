"""Verify complete AgentHack submission package — run before Devpost submit."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "LICENSE",
    "README.md",
    "SUBMIT.md",
    "AGENTS.md",
    "package.json",
    "requirements.txt",
    "uipath/maestro/caseplan.json",
    "uipath/solution/DeltaOps/DeltaOps.uipx",
    "uipath/solution/DeltaOps/solution-metadata.json",
    "uipath/solution/DeltaOps/DeltaOpsMaestroCase/project.uiproj",
    "uipath/solution/DeltaOps/DeltaOpsMaestroCase/caseplan.json",
    "uipath/coded-agents/uipath.json",
    "uipath/data-fabric/entities/PolicyChangeCase.json",
    "uipath/action-apps/compliance_review_form.json",
    "uipath/labs/import_checklist.json",
    "codex_prompts/CODEX_MASTER.md",
    "codex_prompts/prompts.json",
    "codex_prompts/PATCH_KYC_POLICY.md",
    "docs/AGENTHACK_RESOURCES_MAP.md",
    "docs/NO_LABS_SUBMISSION_GUIDE.md",
    "docs/LABS_IMPORT_PLAYBOOK.md",
    "docs/JUDGING_CRITERIA_ALIGNMENT.md",
    "docs/devpost_submission_draft.md",
    "docs/demo_script.md",
    "docs/demo_script_no_labs.md",
    "docs/agenthack_submission_checklist.md",
    "docs/coding_agent_evidence.md",
    "docs/UIPATH_OFFICIAL_ALIGNMENT.md",
    "docs/DeltaOps_Presentation.pptx",
    "docs/screenshots/README.md",
    "agent_builder_prompts/change_intake_agent.md",
    "outputs/case_state.json",
    "outputs/test_report.json",
    "outputs/audit_evidence_pack.md",
]

REQUIRED_OUTPUTS = [
    "outputs/impact_result.json",
    "outputs/deployment_status.json",
    "outputs/risk_route.json",
]


def check_files() -> list[str]:
    missing = [f for f in REQUIRED_FILES if not (ROOT / f).exists()]
    missing += [f for f in REQUIRED_OUTPUTS if not (ROOT / f).exists()]
    return missing


def check_caseplan() -> list[str]:
    errors = []
    caseplan = json.loads((ROOT / "uipath/maestro/caseplan.json").read_text(encoding="utf-8"))
    if len(caseplan.get("stages", [])) != 9:
        errors.append(f"Expected 9 stages, got {len(caseplan.get('stages', []))}")
    if len(caseplan.get("secondaryStages", [])) < 3:
        errors.append("Expected 3+ secondary stages")
    if len(caseplan.get("cmmnRules", [])) < 5:
        errors.append("Expected 5+ CMMN rules")
    return errors


def check_prompts() -> list[str]:
    errors = []
    manifest = json.loads((ROOT / "codex_prompts/prompts.json").read_text(encoding="utf-8"))
    if len(manifest.get("prompts", [])) < 14:
        errors.append(f"Expected 14+ prompts, got {len(manifest.get('prompts', []))}")
    for p in manifest.get("prompts", []):
        if not (ROOT / p["file"]).exists():
            errors.append(f"Missing prompt: {p['file']}")
    return errors


def run_pytest() -> bool:
    result = subprocess.run(
        [sys.executable, "scripts/run_tests.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return result.returncode == 0


def main() -> int:
    print("DeltaOps — AgentHack Submission Verification")
    print("=" * 56)
    ok = True

    missing = check_files()
    if missing:
        ok = False
        print(f"MISSING FILES ({len(missing)}):")
        for f in missing:
            print(f"  - {f}")
    else:
        print(f"FILES: {len(REQUIRED_FILES) + len(REQUIRED_OUTPUTS)} required artifacts OK")

    for label, fn in [("CASEPLAN", check_caseplan), ("PROMPTS", check_prompts)]:
        errs = fn()
        if errs:
            ok = False
            print(f"{label} ERRORS:")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"{label}: OK")

    print("Running tests...")
    if run_pytest():
        print("TESTS: PASSED")
    else:
        ok = False
        print("TESTS: FAILED")

    result = {
        "ready": ok,
        "track": "Track 1: UiPath Maestro Case",
        "labs_required_for_cloud": True,
        "local_demo_ready": True,
        "playbooks": {
            "no_labs": "docs/NO_LABS_SUBMISSION_GUIDE.md",
            "labs_import": "docs/LABS_IMPORT_PLAYBOOK.md",
            "resources": "docs/AGENTHACK_RESOURCES_MAP.md",
        },
        "devpost": "https://uipath-agenthack.devpost.com/",
        "labs_form": "https://forms.office.com/e/uZBc5TezXA",
    }
    out = ROOT / "outputs" / "submission_readiness.json"
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"\nReport: {out}")
    print("READY FOR DEVPOST SUBMIT" if ok else "FIX ISSUES ABOVE BEFORE SUBMIT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())