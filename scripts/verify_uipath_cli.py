"""Verify UiPath CLI + skills and write evidence for hackathon judging."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.uipath_cli import fetch_cli_status, resolve_uip
OUT = ROOT / "outputs" / "uipath_cli_status.json"
EVIDENCE = ROOT / "docs" / "coding_agent_evidence.md"
SOLUTION_DIR = ROOT / "uipath" / "solution" / "DeltaOps"


def run_cmd(cmd: list[str]) -> dict:
    binary = cmd[0]
    if binary == "uip":
        resolved = resolve_uip()
        if not resolved:
            return {"available": False, "stdout": "", "stderr": "uip not found", "exit_code": -1}
        cmd = [resolved, *cmd[1:]]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=ROOT)
        return {
            "available": True,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "exit_code": result.returncode,
        }
    except Exception as exc:
        return {"available": True, "stdout": "", "stderr": str(exc), "exit_code": -1}


def check_skills_dirs() -> dict[str, bool]:
    candidates = {
        "cursor": ROOT / ".cursor" / "skills",
        "codex": ROOT / ".agents" / "skills",
        "copilot": ROOT / ".github" / "skills",
        "gemini": ROOT / ".gemini" / "skills",
    }
    return {name: path.exists() and any(path.iterdir()) if path.exists() else False for name, path in candidates.items()}


def main() -> None:
    status = fetch_cli_status()
    status["skills_installed"] = check_skills_dirs()
    status.update({
        "project_files": {
            "AGENTS.md": (ROOT / "AGENTS.md").exists(),
            "caseplan.json": (ROOT / "uipath" / "maestro" / "caseplan.json").exists(),
            "studio_caseplan.json": (
                ROOT / "uipath" / "solution" / "DeltaOps" / "DeltaOpsMaestroCase" / "caseplan.json"
            ).exists(),
            "solution_uipx": (SOLUTION_DIR / "DeltaOps.uipx").exists(),
            "maestro_case_project": (SOLUTION_DIR / "DeltaOpsMaestroCase" / "project.uiproj").exists(),
            "solution_zip": (ROOT / "outputs" / "solution-pack" / "DeltaOps_2.0.0.zip").exists(),
            "codex_master": (ROOT / "codex_prompts" / "CODEX_MASTER.md").exists(),
            "codex_manifest": (ROOT / "codex_prompts" / "prompts.json").exists(),
            "cursor_skills": (ROOT / ".cursor" / "skills" / "uipath-maestro-case").exists(),
        },
        "references": {
            "cli_docs": "https://docs.uipath.com/uipath-cli/standalone/latest/user-guide/about-uipath-cli",
            "cli_npm": "https://www.npmjs.com/package/@uipath/cli",
            "skills_repo": "https://github.com/UiPath/skills",
        },
    })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(status, indent=2), encoding="utf-8")

    logged_in = status.get("login", {}).get("logged_in") or "Logged in" in status["login_status"].get("stdout", "")
    skills_any = any(status["skills_installed"].values())

    print("DeltaOps — UiPath CLI Verification")
    print("=" * 50)
    print(f"uip CLI:     {'OK' if status['uip_version']['available'] else 'NOT INSTALLED'}")
    print(f"Login:       {'OK' if logged_in else 'Run: uip login'}")
    print(f"Skills:      {status['skills_installed']}")
    print(f"Solution:    {'OK' if status['project_files']['solution_uipx'] else 'MISSING'}")
    print(f"Pack zip:    {'OK' if status['project_files']['solution_zip'] else 'run npm run solution:pack'}")
    print(f"Evidence:    {OUT}")

    _update_evidence_snippet(status, logged_in, skills_any)
    print("\nNext: uip login && npm run start")


def _update_evidence_snippet(status: dict, logged_in: bool, skills_any: bool) -> None:
    if not EVIDENCE.exists():
        return
    snippet = f"""

## UiPath CLI verification ({status['checked_at'][:10]})

| Check | Status |
|---|---|
| `@uipath/cli` installed | {status['uip_version']['available']} |
| `uip login` session | {logged_in} |
| Skills installed locally | {skills_any} |
| Solution `.uipx` | {status['project_files']['solution_uipx']} |
| Status artifact | `outputs/uipath_cli_status.json` |

Install commands:
```bash
npm install -g @uipath/cli
npm run setup:maestro
uip login
```
"""
    content = EVIDENCE.read_text(encoding="utf-8")
    marker = "## UiPath CLI verification"
    if marker in content:
        head, _, tail = content.partition(marker)
        tail = tail.split("\n## ", 1)
        tail = tail[1] if len(tail) > 1 else ""
        content = head.rstrip() + snippet + (f"\n## {tail}" if tail else "")
    else:
        content += snippet
    EVIDENCE.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()