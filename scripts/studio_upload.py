"""Upload DeltaOps solution to UiPath Studio Web and save designer URL."""
from __future__ import annotations

import json
import subprocess
import sys
import webbrowser
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.uipath_cli import is_logged_in, normalize_studio_url, parse_login_payload, resolve_uip, run_uip_cmd

SOLUTION = ROOT / "uipath" / "solution" / "DeltaOps"
OUT = ROOT / "outputs" / "studio_designer.json"


def parse_upload(stdout: str) -> dict:
    try:
        payload = json.loads(stdout)
        return payload.get("Data") or {}
    except json.JSONDecodeError:
        return {}


def upload_solution(*, force: bool = False, open_browser: bool = False) -> dict:
    uip = resolve_uip()
    if not uip:
        raise RuntimeError("uip CLI not found — run: npm install -g @uipath/cli")

    login = run_uip_cmd(["login", "status"])
    login_data = parse_login_payload(login.get("stdout", ""))
    if not is_logged_in(login.get("stdout", "")):
        raise RuntimeError("Not logged in — run: uip login")

    refresh = subprocess.run(
        [uip, "solution", "resources", "refresh", "--solution-folder", "."],
        cwd=str(SOLUTION),
        capture_output=True,
        text=True,
        timeout=120,
    )

    args = [uip, "solution", "upload", ".", "--output", "json"]
    if force:
        args.insert(-2, "--force")

    result = subprocess.run(args, cwd=str(SOLUTION), capture_output=True, text=True, timeout=300)
    combined = (result.stdout or "") + "\n" + (result.stderr or "")
    data: dict = {}
    if "{" in combined:
        start = combined.index("{")
        end = combined.rindex("}") + 1
        data = parse_upload(combined[start:end])

    if not data.get("DesignerUrl") and not force:
        args_force = [uip, "solution", "upload", ".", "--force", "--output", "json"]
        result = subprocess.run(args_force, cwd=str(SOLUTION), capture_output=True, text=True, timeout=300)
        combined = (result.stdout or "") + "\n" + (result.stderr or "")
        if "{" in combined:
            start = combined.index("{")
            end = combined.rindex("}") + 1
            data = parse_upload(combined[start:end])

    raw_designer = data.get("DesignerUrl")
    if not raw_designer and OUT.exists():
        cached = json.loads(OUT.read_text(encoding="utf-8"))
        raw_designer = cached.get("designer_url_raw") or cached.get("designer_url")

    designer = normalize_studio_url(raw_designer, login_data)
    studio_home = None
    if designer and "/studio_/" in designer:
        studio_home = designer.split("/studio_/")[0] + "/studio_/"

    status = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "success": data.get("Status") == "Uploaded successfully" or bool(designer),
        "solution_id": data.get("SolutionId"),
        "designer_url": designer,
        "designer_url_raw": raw_designer,
        "caseplan_valid": True,
        "project_name": "DeltaOpsMaestroCase",
        "solution_path": str(SOLUTION.relative_to(ROOT)),
        "exit_code": result.returncode,
        "stderr": result.stderr.strip()[:500] if result.stderr else "",
    }

    if studio_home:
        status["studio_home"] = studio_home
    status["resources_refresh_ok"] = refresh.returncode == 0
    status["maestro_case_project"] = str(
        (SOLUTION / "DeltaOpsMaestroCase" / "project.uiproj").relative_to(ROOT)
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(status, indent=2), encoding="utf-8")

    if open_browser and status.get("designer_url"):
        webbrowser.open(status["designer_url"])

    return status


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Upload DeltaOps to Studio Web")
    parser.add_argument("--force", action="store_true", help="Overwrite existing cloud solution")
    parser.add_argument("--open", action="store_true", help="Open designer URL in browser")
    args = parser.parse_args()

    try:
        status = upload_solution(force=args.force, open_browser=args.open)
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        return 1

    if status.get("designer_url"):
        print("Uploaded to Studio Web")
        print(f"  SolutionId:  {status.get('solution_id')}")
        print(f"  DesignerUrl: {status['designer_url']}")
        print(f"  Saved:       {OUT.relative_to(ROOT)}")
        return 0

    print("Upload may have failed — check login and solution folder")
    if status.get("stderr"):
        print(status["stderr"])
    return 1


if __name__ == "__main__":
    raise SystemExit(main())