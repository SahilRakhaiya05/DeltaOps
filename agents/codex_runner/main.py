"""Codex runner agent — Maestro 'Patch with Coding Agent' stage."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from agents.codex_runner.workflow import list_prompts, load_manifest, run_workflow

ROOT = Path(__file__).resolve().parents[2]


def get_prompt_manifest() -> dict:
    return load_manifest()


def run_codex_stage(case_id: str, prompt_id: str = "patch_kyc") -> dict:
    return run_workflow(case_id, prompt_id)


def main() -> None:
    parser = argparse.ArgumentParser(description="DeltaOps Codex runner")
    parser.add_argument("--case-id", default="DOP-2026-001")
    parser.add_argument("--prompt-id", default="patch_kyc")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()

    if args.list:
        for p in list_prompts():
            print(f"{p['id']}: {p.get('name', p['id'])}")
        return

    result = run_codex_stage(args.case_id, args.prompt_id)
    ok = result["pytest_full"]["success"]
    print(f"Codex workflow: {'OK' if ok else 'FAIL'} → outputs/{args.case_id}/codex_workflow.json")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()