# Patch Summary — DOP-2026-AAA9

**Domain:** banking_kyc
**Coding agent:** Codex / Grok Build
**Date:** 2026-06-28

## Files changed

- `rules/hr_policy.yaml`
- `rules/kyc_policy.yaml`
- `tests/test_hr_policy.py`
- `tests/test_kyc_policy.py`

## Validation

- Rules: `rules/kyc_policy.yaml`
- Tests: `tests/test_kyc_policy.py`
- Command: `python -m pytest -q`

## UiPath CLI

Use `uip skills install --agent codex --local` when CLI credentials available.