"""Resolve UiPath CLI (`uip`) on Windows and POSIX."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def resolve_uip() -> str | None:
    found = shutil.which("uip")
    if found:
        return found
    if os.name == "nt":
        npm_uip = Path(os.environ.get("APPDATA", "")) / "npm" / "uip.cmd"
        if npm_uip.is_file():
            return str(npm_uip)
    return None


def run_uip_cmd(args: list[str], *, cwd: Path | None = None, timeout: int = 60) -> dict:
    """Run a uip subcommand and return stdout/stderr metadata."""
    uip = resolve_uip()
    if not uip:
        return {"available": False, "stdout": "", "stderr": "uip not found", "exit_code": -1}
    try:
        result = subprocess.run(
            [uip, *args],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(cwd) if cwd else None,
        )
        return {
            "available": True,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "exit_code": result.returncode,
        }
    except Exception as exc:
        return {"available": True, "stdout": "", "stderr": str(exc), "exit_code": -1}


def parse_login_payload(stdout: str) -> dict:
    """Parse JSON from `uip login status`."""
    if not stdout:
        return {}
    try:
        payload = json.loads(stdout)
        return payload.get("Data") or {}
    except json.JSONDecodeError:
        return {}


def is_logged_in(login_stdout: str) -> bool:
    data = parse_login_payload(login_stdout)
    return data.get("Status") == "Logged in"


def normalize_studio_url(url: str | None, login_data: dict | None = None) -> str | None:
    """Ensure Studio Web URLs include tenant segment when missing."""
    if not url or "/studio_/" not in url:
        return url
    parts = url.split("/studio_/")
    base = parts[0]
    rest = "studio_/" + parts[1]
    segments = [s for s in base.replace("https://", "").split("/") if s]
    if len(segments) >= 3:
        return url
    org = (login_data or {}).get("Organization") or (segments[1] if len(segments) > 1 else None)
    tenant = (login_data or {}).get("Tenant") or "DefaultTenant"
    if org:
        return f"https://cloud.uipath.com/{org}/{tenant}/{rest}"
    return url


def fetch_cli_status(*, write_cache: Path | None = None) -> dict:
    """Live UiPath CLI status for dashboard and verification."""
    login = run_uip_cmd(["login", "status"])
    login_data = parse_login_payload(login.get("stdout", ""))
    status = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "uip_path": resolve_uip(),
        "uip_version": run_uip_cmd(["--version"]),
        "login_status": login,
        "login": {
            "logged_in": login_data.get("Status") == "Logged in",
            "status": login_data.get("Status", "Unknown"),
            "organization": login_data.get("Organization"),
            "tenant": login_data.get("Tenant"),
            "base_url": login_data.get("BaseUrl"),
            "expiration": login_data.get("ExpirationDate"),
        },
        "tools_list": run_uip_cmd(["tools", "list"]),
    }
    if write_cache:
        write_cache.parent.mkdir(parents=True, exist_ok=True)
        write_cache.write_text(json.dumps(status, indent=2), encoding="utf-8")
    return status