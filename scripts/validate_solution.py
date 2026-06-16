"""Validate UiPath solution structure before pack/publish."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SOLUTION_DIR = ROOT / "uipath" / "solution" / "DeltaOps"
UIPX = SOLUTION_DIR / "DeltaOps.uipx"
METADATA = SOLUTION_DIR / "solution-metadata.json"
LEGACY_METADATA = ROOT / "uipath" / "solution" / "DeltaOps.uipx" / "solution.json"

STUDIO_CASEPLAN = SOLUTION_DIR / "DeltaOpsMaestroCase" / "caseplan.json"

REQUIRED = [
    "uipath/solution/DeltaOps/DeltaOps.uipx",
    "uipath/solution/DeltaOps/DeltaOpsMaestroCase/project.uiproj",
    "uipath/solution/DeltaOps/DeltaOpsMaestroCase/caseplan.json",
    "uipath/maestro/caseplan.json",
    "uipath/api-workflows/impact-mapping.json",
    "uipath/api-workflows/validate-policy.json",
    "uipath/api-workflows/deploy-staging.json",
    "uipath/coded-agents/uipath.json",
    "uipath/coded-agents/pyproject.toml",
    "uipath/action-apps/compliance_review_form.json",
    "uipath/data-fabric/entities/PolicyChangeCase.json",
    "docs/UIPATH_OFFICIAL_ALIGNMENT.md",
    "AGENTS.md",
    "package.json",
    ".cursor/rules/deltaops.mdc",
]


def main() -> int:
    missing = [f for f in REQUIRED if not (ROOT / f).exists()]
    if missing:
        print("MISSING:", ", ".join(missing))
        return 1

    if not METADATA.exists() and LEGACY_METADATA.exists():
        print("WARN: using legacy solution metadata path")

    metadata_path = METADATA if METADATA.exists() else LEGACY_METADATA
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    uipx = json.loads(UIPX.read_text(encoding="utf-8"))
    caseplan = json.loads((ROOT / "uipath/maestro/caseplan.json").read_text(encoding="utf-8"))
    studio = json.loads(STUDIO_CASEPLAN.read_text(encoding="utf-8"))

    assert metadata["name"] == "DeltaOps"
    assert len(uipx.get("Projects", [])) >= 1, "Solution needs at least one registered project"
    assert len(caseplan["stages"]) == 9, f"Expected 9 stages, got {len(caseplan['stages'])}"
    assert len(caseplan.get("secondaryStages", [])) >= 3
    assert len(caseplan.get("cmmnRules", [])) >= 5
    assert "slas" in caseplan
    assert "caseEntity" in caseplan
    assert studio.get("version") == "23.0.0"
    studio_primary = sum(1 for n in studio.get("nodes", []) if n.get("type") == "case-management:Stage")
    studio_secondary = sum(1 for n in studio.get("nodes", []) if n.get("type") == "case-management:ExceptionStage")
    assert studio_primary == 9, f"Studio caseplan needs 9 primary stages, got {studio_primary}"
    assert studio_secondary >= 3, f"Studio caseplan needs 3 secondary stages, got {studio_secondary}"

    zip_path = ROOT / "outputs" / "solution-pack" / "DeltaOps_2.0.0.zip"
    print("Solution structure: VALID")
    print(f"  uipx projects: {len(uipx['Projects'])}")
    print(f"  Maestro stages: {len(caseplan['stages'])}")
    print(f"  Studio stages: {studio_primary} primary + {studio_secondary} secondary")
    print(f"  Secondary stages: {len(caseplan.get('secondaryStages', []))}")
    print(f"  CMMN rules: {len(caseplan.get('cmmnRules', []))}")
    print(f"  Pack artifact: {'yes' if zip_path.exists() else 'run npm run solution:pack'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())