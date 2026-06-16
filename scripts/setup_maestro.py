"""One-shot Maestro Case + UiPath CLI setup and verification."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.uipath_cli import resolve_uip

SOLUTION_DIR = ROOT / "uipath" / "solution" / "DeltaOps"
TOOLS = [
    "@uipath/maestro-tool",
    "@uipath/solution-tool",
    "@uipath/api-workflow-tool",
]


def run(cmd: list[str], *, cwd: Path | None = None, timeout: int = 180) -> dict:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    try:
        result = subprocess.run(
            cmd,
            cwd=str(cwd or ROOT),
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        return {
            "ok": result.returncode == 0,
            "exit_code": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
        }
    except Exception as exc:
        return {"ok": False, "exit_code": -1, "stdout": "", "stderr": str(exc)}


def ensure_cli() -> str:
    uip = resolve_uip()
    if uip:
        return uip
    print("Installing @uipath/cli…")
    install = run([shutil.which("npm") or "npm", "install", "-g", "@uipath/cli"], timeout=300)
    if not install["ok"]:
        raise SystemExit(f"Failed to install @uipath/cli: {install['stderr']}")
    uip = resolve_uip()
    if not uip:
        raise SystemExit("uip installed but not found on PATH — restart terminal or add %APPDATA%\\npm")
    return uip


def main() -> int:
    print("DeltaOps — Maestro Case setup")
    print("=" * 50)

    uip = ensure_cli()
    print(f"uip: {run([uip, '--version'])['stdout'] or 'ok'}")

    print("\n[1/8] Python dependencies")
    pip = run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], timeout=300)
    if not pip["ok"]:
        print("WARN: pip install issues:", pip["stderr"][:200])

    print("\n[2/8] UiPath CLI tools (Maestro, Solution, API Workflow)")
    for tool in TOOLS:
        res = run([uip, "tools", "install", tool], timeout=300)
        status = "OK" if res["ok"] else "WARN"
        print(f"  {status} {tool}")

    print("\n[3/8] UiPath skills (Cursor, local)")
    skills = run([uip, "skills", "install", "--agent", "cursor", "--local"], timeout=300)
    print("  OK" if skills["ok"] else f"  WARN: {skills['stderr'][:120]}")

    print("\n[4/8] Solution scaffold")
    metadata_src = ROOT / "uipath" / "solution" / "DeltaOps.uipx" / "solution.json"
    metadata_dst = SOLUTION_DIR / "solution-metadata.json"
    if metadata_src.exists() and not metadata_dst.exists():
        metadata_dst.parent.mkdir(parents=True, exist_ok=True)
        data = json.loads(metadata_src.read_text(encoding="utf-8"))
        data["deployment"]["commands"] = [
            "uip solution pack uipath/solution/DeltaOps outputs/solution-pack --name DeltaOps --version 2.0.0",
            "uip solution publish outputs/solution-pack/DeltaOps_2.0.0.zip",
            "uip solution deploy run",
        ]
        metadata_dst.write_text(json.dumps(data, indent=2), encoding="utf-8")

    uipx = SOLUTION_DIR / "DeltaOps.uipx"
    case_project = SOLUTION_DIR / "DeltaOpsMaestroCase" / "project.uiproj"
    if not uipx.exists():
        init = run([uip, "solution", "init", str(SOLUTION_DIR)], timeout=120)
        if not init["ok"]:
            print("  FAIL solution init:", init["stderr"][:200])
            return 1
    if not case_project.exists():
        init_case = run([uip, "maestro", "case", "init", "DeltaOpsMaestroCase"], cwd=SOLUTION_DIR, timeout=120)
        if not init_case["ok"]:
            print("  FAIL maestro case init:", init_case["stderr"][:200])
            return 1
    print(f"  OK solution at {SOLUTION_DIR.relative_to(ROOT)}")

    print("\n[5/8] Studio caseplan (Maestro Case project)")
    sync = run([sys.executable, "scripts/sync_studio_caseplan.py"])
    print("  OK studio caseplan" if sync["ok"] else f"  FAIL: {sync['stderr'][:120]}")

    print("\n[6/8] Pack solution (local)")
    pack_dir = ROOT / "outputs" / "solution-pack"
    pack_dir.mkdir(parents=True, exist_ok=True)
    pack = run(
        [uip, "solution", "pack", ".", str(pack_dir), "--name", "DeltaOps", "--version", "2.0.0"],
        cwd=SOLUTION_DIR,
        timeout=300,
    )
    zip_path = pack_dir / "DeltaOps_2.0.0.zip"
    packed = zip_path.exists()
    print(f"  {'OK' if packed else 'WARN'} pack -> {zip_path.relative_to(ROOT) if packed else pack['stderr'][:120]}")

    print("\n[7/8] Project validators")
    validators = [
        run([sys.executable, "scripts/validate_solution.py"]),
        run([sys.executable, "scripts/verify_uipath_cli.py"]),
        run([sys.executable, "scripts/verify_golden_path.py"]),
    ]
    for name, res in zip(["validate_solution", "verify_uipath_cli", "golden_path"], validators):
        print(f"  {'OK' if res['ok'] else 'FAIL'} {name}")

    print("\n[8/8] Test suite")
    tests = run([sys.executable, "scripts/run_tests.py"], timeout=600)
    print("  OK pytest" if tests["ok"] else "  FAIL pytest")

    login = run([uip, "login", "status"])
    logged_in = "Logged in" in login.get("stdout", "")

    studio_status_path = ROOT / "outputs" / "studio_caseplan_status.json"
    studio_valid = False
    if studio_status_path.exists():
        studio_valid = json.loads(studio_status_path.read_text(encoding="utf-8")).get("skeleton_valid", False)

    report = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "uip_version": run([uip, "--version"])["stdout"],
        "logged_in": logged_in,
        "solution_dir": str(SOLUTION_DIR.relative_to(ROOT)),
        "solution_packed": packed,
        "solution_zip": str(zip_path.relative_to(ROOT)) if packed else None,
        "studio_caseplan_valid": studio_valid,
        "skills_cursor": (ROOT / ".cursor" / "skills").exists(),
        "tests_passed": tests["ok"],
        "next_steps": [],
    }
    if not logged_in:
        report["next_steps"].extend(
            [
                "Run: npm run login",
                "Then: node scripts/uip.js solution publish outputs/solution-pack/DeltaOps_2.0.0.zip",
            ]
        )
    elif logged_in and packed:
        report["next_steps"].append(
            "node scripts/uip.js solution publish outputs/solution-pack/DeltaOps_2.0.0.zip"
        )
        report["next_steps"].append("node scripts/uip.js solution deploy run")
    report["next_steps"].append("npm run start → http://localhost:8000")

    out = ROOT / "outputs" / "maestro_setup_status.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nReport: {out.relative_to(ROOT)}")

    ok = packed and sync["ok"] and validators[0]["ok"] and validators[2]["ok"] and tests["ok"]
    if not logged_in:
        print("\nLocal mode ready. Run `uip login` for Automation Cloud publish/deploy.")
    print("SETUP COMPLETE" if ok else "SETUP FINISHED WITH WARNINGS")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())