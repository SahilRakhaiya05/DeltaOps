"""CLI entrypoint for Codex coding-agent evidence workflow."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agents.codex_runner.workflow import list_prompts, run_workflow  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Codex coding-agent evidence workflow")
    parser.add_argument("--case-id", default="DOP-2026-001")
    parser.add_argument("--prompt-id", default=None, help="e.g. banking_kyc, patch_kyc")
    parser.add_argument("--list", action="store_true", help="List available prompts")
    parser.add_argument("--out-dir", default=None)
    args = parser.parse_args()

    if args.list:
        for p in list_prompts():
            print(f"{p['id']:25} {p.get('file', '')}")
        return 0

    out = Path(args.out_dir) if args.out_dir else None
    result = run_workflow(args.case_id, args.prompt_id, out)
    print(json.dumps({
        "case_id": result["case_id"],
        "pytest": result["pytest_full"]["success"],
        "solution": result["solution_validate"]["success"],
        "evidence": f"outputs/{args.case_id}/codex_workflow.json",
        "prompt": result.get("recommended_prompt"),
    }, indent=2))
    return 0 if result["pytest_full"]["success"] else 1


if __name__ == "__main__":
    raise SystemExit(main())