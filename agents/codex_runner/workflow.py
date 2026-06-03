"""Codex / Cursor coding-agent evidence workflow core."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "codex_prompts" / "prompts.json"
SUMMARY = ROOT / "outputs" / "codex_patch_summary.md"


def load_manifest() -> dict:
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {"prompts": []}


def list_prompts() -> list[dict]:
    return load_manifest().get("prompts", [])


def run_pytest(extra_args: list[str] | None = None) -> dict:
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:pytest_asyncio"]
    if extra_args:
        cmd.extend(extra_args)
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, timeout=300)
    return {
        "success": result.returncode == 0,
        "command": " ".join(cmd),
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
        "exit_code": result.returncode,
    }


def run_validate_solution() -> dict:
    result = subprocess.run(
        [sys.executable, "scripts/validate_solution.py"],
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=60,
    )
    return {
        "success": result.returncode == 0,
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
    }


def capture_git_diff() -> str | None:
    try:
        result = subprocess.run(
            ["git", "diff", "--stat"],
            capture_output=True,
            text=True,
            cwd=ROOT,
            timeout=30,
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return None


def run_workflow(case_id: str, prompt_id: str | None = None, out_dir: Path | None = None) -> dict:
    out_dir = out_dir or (ROOT / "outputs" / case_id)
    out_dir.mkdir(parents=True, exist_ok=True)

    workflow: dict = {
        "case_id": case_id,
        "prompt_id": prompt_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": "codex",
        "steps": [],
    }

    prompts = list_prompts()
    if prompt_id:
        match = next((p for p in prompts if p["id"] == prompt_id), None)
        workflow["prompt"] = match
    else:
        workflow["prompt"] = next((p for p in prompts if p["id"] == "patch_kyc"), None)

    from agents.uipath_cli_agent.main import run_coding_agent_workflow

    cli_workflow = run_coding_agent_workflow(case_id, out_dir)
    workflow["cli_steps"] = cli_workflow.get("steps", [])
    workflow["steps"].append({"label": "UiPath CLI check", "result": cli_workflow})

    pytest_full = run_pytest()
    workflow["pytest_full"] = pytest_full
    workflow["steps"].append({"label": "Full pytest", "success": pytest_full["success"]})

    solution = run_validate_solution()
    workflow["solution_validate"] = solution
    workflow["steps"].append({"label": "Solution validate", "success": solution["success"]})

    diff = capture_git_diff()
    if diff:
        diff_path = out_dir / "codex_diff_stat.txt"
        diff_path.write_text(diff, encoding="utf-8")
        workflow["git_diff_stat"] = str(diff_path)

    workflow["manifest"] = str(MANIFEST.relative_to(ROOT)).replace("\\", "/")
    prompt = workflow.get("prompt") or {}
    workflow["recommended_prompt"] = prompt.get("file", "codex_prompts/PATCH_KYC_POLICY.md")

    out_json = out_dir / "codex_workflow.json"
    out_json.write_text(json.dumps(workflow, indent=2), encoding="utf-8")

    _write_summary_snippet(workflow)
    return workflow


def _write_summary_snippet(workflow: dict) -> None:
    lines = [
        "",
        f"## Codex workflow run ({workflow['timestamp'][:10]})",
        "",
        f"- **Case:** {workflow['case_id']}",
        f"- **Prompt:** {workflow.get('recommended_prompt', '—')}",
        f"- **Pytest:** {'PASSED' if workflow['pytest_full']['success'] else 'FAILED'}",
        f"- **Solution validate:** {'PASSED' if workflow['solution_validate']['success'] else 'FAILED'}",
        f"- **Evidence:** `outputs/{workflow['case_id']}/codex_workflow.json`",
    ]
    content = SUMMARY.read_text(encoding="utf-8") if SUMMARY.exists() else "# Codex Patch Summary\n"
    marker = f"## Codex workflow run ({workflow['timestamp'][:10]})"
    if marker not in content:
        SUMMARY.parent.mkdir(parents=True, exist_ok=True)
        SUMMARY.write_text(content + "\n".join(lines) + "\n", encoding="utf-8")