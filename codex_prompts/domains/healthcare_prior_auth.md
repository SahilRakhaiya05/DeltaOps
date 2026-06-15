You are the Coding Patch Agent for **DeltaOps** (UiPath AgentHack 2026 — Maestro Case).

**Domain:** Healthcare Prior Auth (`healthcare_prior_auth`)
**Policy sample:** `sample_data/policy_change_examples/healthcare_prior_auth_update.txt`

## Policy change context

Read the demo policy file and apply its requirements to the automation rules.

## Your tasks

1. Read `AGENTS.md` and `codex_prompts/CODEX_MASTER.md`.
2. Inspect `rules/healthcare_policy.yaml` and `tests/test_healthcare_policy.py`.
3. Update `rules/healthcare_policy.yaml` to match the policy change.
4. Update `agents/validation_agent/validators.py` only if the domain evaluator needs changes.
5. Add or update tests under `tests/` for this domain.
6. Run: `python -m pytest -q tests/test_universal_domains.py tests/test_kyc_policy.py -k "healthcare_prior_auth"` (or full suite).
7. Write `outputs/codex_patch_summary.md` with files changed, test command, and result.
8. If `uip` CLI is available: `uip skills list` and `python scripts/validate_solution.py`. Otherwise document the skip honestly.

## Allowed directories

- `rules/`
- `tests/`
- `agents/validation_agent/`
- `agents/impact_agent/` (only if impact keywords change)
- `outputs/`

## UiPath skills (install first)

```bash
npm install -g @uipath/cli
uip login
uip skills install --agent codex --local
```

Do not modify secrets, `.uipath/`, or production credentials.
