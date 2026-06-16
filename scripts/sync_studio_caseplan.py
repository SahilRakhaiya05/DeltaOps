"""Ensure Studio-format caseplan exists and passes UiPath CLI skeleton validation."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.uipath_cli import resolve_uip

CASE_PROJECT = ROOT / "uipath" / "solution" / "DeltaOps" / "DeltaOpsMaestroCase"
STUDIO_CASEPLAN = CASE_PROJECT / "caseplan.json"
REFERENCE_CASEPLAN = ROOT / "uipath" / "maestro" / "caseplan.json"


def _stage_count(caseplan: dict) -> tuple[int, int]:
    nodes = caseplan.get("nodes", [])
    primary = sum(1 for n in nodes if n.get("type") == "case-management:Stage")
    secondary = sum(1 for n in nodes if n.get("type") == "case-management:ExceptionStage")
    return primary, secondary


def validate_skeleton(uip: str, caseplan_path: Path) -> dict:
    result = subprocess.run(
        [uip, "maestro", "case", "validate", str(caseplan_path), "--skeleton", "--output", "json"],
        capture_output=True,
        text=True,
        timeout=120,
        cwd=ROOT,
    )
    ok = result.returncode == 0
    message = ""
    if result.stdout.strip():
        try:
            payload = json.loads(result.stdout)
            message = payload.get("Message", "") or payload.get("Data", {}).get("Status", "")
            ok = payload.get("Result") == "Success" or ok
        except json.JSONDecodeError:
            message = result.stdout.strip()[:300]
    if not ok and result.stderr.strip():
        message = (message + " " + result.stderr.strip())[:400]
    return {"ok": ok, "message": message.strip(), "exit_code": result.returncode}


def main() -> int:
    uip = resolve_uip()
    if not uip:
        print("uip CLI not found — run npm run setup:cli")
        return 1

    enrich = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "enrich_studio_caseplan.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if enrich.returncode != 0:
        print(enrich.stderr or enrich.stdout)
        return enrich.returncode

    if not STUDIO_CASEPLAN.exists():
        print(f"MISSING studio caseplan: {STUDIO_CASEPLAN.relative_to(ROOT)}")
        return 1

    studio = json.loads(STUDIO_CASEPLAN.read_text(encoding="utf-8"))
    reference = json.loads(REFERENCE_CASEPLAN.read_text(encoding="utf-8"))
    primary, secondary = _stage_count(studio)
    ref_primary = len(reference.get("stages", []))
    ref_secondary = len(reference.get("secondaryStages", []))

    print("Studio caseplan sync")
    print(f"  path: {STUDIO_CASEPLAN.relative_to(ROOT)}")
    print(f"  primary stages: {primary} (reference {ref_primary})")
    print(f"  secondary stages: {secondary} (reference {ref_secondary})")

    if primary != ref_primary or secondary != ref_secondary:
        print("WARN: stage counts differ from reference caseplan")

    validation = validate_skeleton(uip, STUDIO_CASEPLAN)
    status = "OK" if validation["ok"] else "FAIL"
    print(f"  skeleton validate: {status}")
    if validation["message"]:
        print(f"  detail: {validation['message'][:200]}")

    report = {
        "studio_caseplan": str(STUDIO_CASEPLAN.relative_to(ROOT)),
        "reference_caseplan": str(REFERENCE_CASEPLAN.relative_to(ROOT)),
        "primary_stages": primary,
        "secondary_stages": secondary,
        "skeleton_valid": validation["ok"],
        "validation_message": validation["message"],
    }
    out = ROOT / "outputs" / "studio_caseplan_status.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"  report: {out.relative_to(ROOT)}")
    return 0 if validation["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())