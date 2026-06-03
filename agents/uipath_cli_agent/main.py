"""UiPath CLI bridge agent — runs uip commands and records hackathon evidence."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]


def _resolve_uip() -> str | None:
    """Find uip binary including npm global on Windows."""
    found = shutil.which("uip")
    if found:
        return found
    import os
    npm_global = os.path.join(os.environ.get("APPDATA", ""), "npm", "uip.cmd")
    if os.path.isfile(npm_global):
        return npm_global
    return shutil.which("npx")


def run_uip(args: list[str], timeout: int = 60) -> dict[str, Any]:
    """Execute a uip CLI command and capture output."""
    uip_bin = _resolve_uip()
    if not uip_bin:
        return {
            "success": False,
            "command": " ".join(["uip", *args]),
            "error": "uip CLI not installed. Run: npm install -g @uipath/cli",
            "install_url": "https://www.npmjs.com/package/@uipath/cli",
        }
    cmd = [uip_bin, *args] if uip_bin.endswith(("uip", "uip.cmd", "uip.exe")) else [uip_bin, "@uipath/cli", *args]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=ROOT)
        return {
            "success": result.returncode == 0,
            "command": " ".join(cmd),
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "exit_code": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "command": " ".join(cmd), "error": "timeout"}
    except Exception as exc:
        return {"success": False, "command": " ".join(cmd), "error": str(exc)}


def run_coding_agent_workflow(case_id: str, out_dir: Path) -> dict[str, Any]:
    """Standard coding-agent + UiPath CLI workflow for demo evidence."""
    out_dir.mkdir(parents=True, exist_ok=True)
    workflow = {
        "case_id": case_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "steps": [],
    }

    steps = [
        (["--version"], "Check CLI version"),
        (["login", "status"], "Check login session"),
        (["skills", "list"], "List installed skills"),
    ]

    for args, label in steps:
        result = run_uip(args)
        result["label"] = label
        workflow["steps"].append(result)

    # Local validation always runs (does not need uip login)
    pytest = subprocess.run(
        ["python", "-m", "pytest", "-q", "tests/test_kyc_policy.py"],
        capture_output=True, text=True, cwd=ROOT, timeout=120,
    )
    workflow["pytest"] = {
        "success": pytest.returncode == 0,
        "stdout": pytest.stdout.strip(),
        "stderr": pytest.stderr.strip(),
    }

    workflow["recommendations"] = [
        "uip login",
        "uip skills install --agent cursor --local",
        "uip skills install --agent codex --local",
        "npm run solution:pack",
        "uip solution publish",
        "uip solution deploy run",
    ]

    out_path = out_dir / "uipath_coding_agent_workflow.json"
    out_path.write_text(json.dumps(workflow, indent=2), encoding="utf-8")

    summary = [
        f"# UiPath Coding Agent Workflow — {case_id}",
        "",
        f"**Timestamp:** {workflow['timestamp']}",
        "",
        "## CLI steps executed",
        "",
    ]
    for step in workflow["steps"]:
        status = "OK" if step.get("success") else "SKIP/FAIL"
        summary.append(f"- `{step.get('command', '')}` — {step.get('label', '')} — **{status}**")

    summary.extend([
        "",
        "## Pytest (local validation)",
        "",
        f"**Result:** {'PASSED' if workflow['pytest']['success'] else 'FAILED'}",
        "",
        "## Skills repo",
        "",
        "https://github.com/UiPath/skills",
        "",
        "## Next commands (with login)",
        "",
        *[f"```bash\n{cmd}\n```" for cmd in workflow["recommendations"]],
    ])

    summary_path = out_dir / "uipath_coding_agent_workflow.md"
    summary_path.write_text("\n".join(summary), encoding="utf-8")

    return workflow


def main() -> None:
    parser = argparse.ArgumentParser(description="Run UiPath CLI coding agent workflow.")
    parser.add_argument("--case-id", default="DOP-2026-001")
    parser.add_argument("--out-dir", default="outputs")
    args = parser.parse_args()

    out_dir = ROOT / args.out_dir / args.case_id
    result = run_coding_agent_workflow(args.case_id, out_dir)
    print(f"Workflow recorded: {out_dir / 'uipath_coding_agent_workflow.json'}")
    print(f"CLI available: {_resolve_uip() is not None}")
    print(f"Pytest: {'PASSED' if result['pytest']['success'] else 'FAILED'}")


if __name__ == "__main__":
    main()