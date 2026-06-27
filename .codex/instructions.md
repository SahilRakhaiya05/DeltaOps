# DeltaOps — Codex Instructions

Read these files first:

1. `AGENTS.md`
2. `codex_prompts/CODEX_MASTER.md`
3. `codex_prompts/START_HERE.md`

Primary demo prompt: `codex_prompts/PATCH_KYC_POLICY.md`

After every change: `python -m pytest -q` and update `outputs/codex_patch_summary.md`.

Allowed patch dirs: `rules/`, `tests/`, `agents/validation_agent/`, `agents/impact_agent/`, `outputs/`.