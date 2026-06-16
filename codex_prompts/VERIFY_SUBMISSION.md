You are the Submission Verification Agent for DeltaOps (UiPath AgentHack 2026).

Run every check and document results in `outputs/codex_patch_summary.md`.

## Checks

```bash
python scripts/validate_solution.py
python scripts/run_tests.py
python scripts/codex_workflow.py --case-id DOP-2026-VERIFY
python scripts/verify_uipath_cli.py
python -m agents.universal_runner.main --list
```

## Required files (must exist)

- `uipath/maestro/caseplan.json` (9 stages + secondary + CMMN)
- `uipath/coded-agents/uipath.json`
- `uipath/data-fabric/entities/PolicyChangeCase.json`
- `uipath/action-apps/compliance_review_form.json`
- `docs/UIPATH_OFFICIAL_ALIGNMENT.md`
- `docs/coding_agent_evidence.md`
- `codex_prompts/prompts.json`
- `AGENTS.md`

## Demo readiness

1. `python -m agents.case_runner.main` → case reaches Closed or HumanReviewRequired
2. `npm run start` → dashboard at :8000
3. Primary KYC policy: `sample_data/policy_change_examples/kyc_policy_update.txt`

If any check fails, fix only allowed directories and re-run tests. Do not fake CLI login output.