"""Build UiPath cloud readiness report for dashboard and submission."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.uipath_cli import fetch_cli_status, is_logged_in

OUT = ROOT / "outputs" / "cloud_readiness.json"
SOLUTION = ROOT / "uipath" / "solution" / "DeltaOps"
PACK = ROOT / "outputs" / "solution-pack" / "DeltaOps_2.0.0.zip"
STUDIO = ROOT / "outputs" / "studio_designer.json"


def build_report() -> dict:
    cli = fetch_cli_status()
    logged_in = cli.get("login", {}).get("logged_in") or is_logged_in(
        cli.get("login_status", {}).get("stdout", "")
    )
    studio = {}
    if STUDIO.exists():
        studio = json.loads(STUDIO.read_text(encoding="utf-8"))

    org = cli.get("login", {}).get("organization")
    tenant = cli.get("login", {}).get("tenant")

    steps = [
        {
            "id": "cli",
            "label": "UiPath CLI installed",
            "done": cli.get("uip_version", {}).get("available", False),
            "command": "npm install -g @uipath/cli",
        },
        {
            "id": "login",
            "label": "Logged in to Automation Cloud",
            "done": logged_in,
            "command": "uip login",
            "detail": f"{org} / {tenant}" if logged_in else None,
        },
        {
            "id": "local_api",
            "label": "Local DeltaOps API running",
            "done": _api_ok(),
            "command": "npm run start",
            "detail": "http://localhost:8000",
        },
        {
            "id": "solution",
            "label": "Maestro Case solution scaffolded",
            "done": (SOLUTION / "DeltaOps.uipx").exists(),
            "detail": str(SOLUTION.relative_to(ROOT)),
        },
        {
            "id": "pack",
            "label": "Solution packed (.zip)",
            "done": PACK.exists(),
            "command": "npm run solution:pack",
        },
        {
            "id": "studio",
            "label": "Uploaded to Studio Web editor",
            "done": bool(studio.get("designer_url")),
            "command": "npm run studio:upload",
            "detail": studio.get("designer_url"),
        },
        {
            "id": "publish",
            "label": "Published to Orchestrator feed",
            "done": False,
            "command": "npm run cloud:publish",
            "optional": True,
        },
        {
            "id": "deploy",
            "label": "Deployed to Orchestrator folder",
            "done": False,
            "command": "npm run cloud:deploy",
            "optional": True,
        },
    ]

    required_done = sum(1 for s in steps if s["done"] and not s.get("optional"))
    required_total = sum(1 for s in steps if not s.get("optional"))

    return {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "logged_in": logged_in,
        "organization": org,
        "tenant": tenant,
        "designer_url": studio.get("designer_url"),
        "studio_home": studio.get("studio_home"),
        "solution_id": studio.get("solution_id"),
        "steps": steps,
        "ready_for_studio": logged_in and bool(studio.get("designer_url")),
        "ready_for_local_demo": required_done >= 5,
        "progress": f"{required_done}/{required_total}",
        "open_studio_command": "npm run studio:open",
        "upload_studio_command": "npm run studio:upload",
    }


def _api_ok() -> bool:
    try:
        import urllib.request

        with urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=2) as resp:
            data = json.loads(resp.read().decode())
            return data.get("service") == "DeltaOps"
    except Exception:
        return False


def main() -> int:
    report = build_report()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Cloud readiness: {report['progress']}")
    if report.get("designer_url"):
        print(f"Studio editor: {report['designer_url']}")
    print(f"Report: {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())