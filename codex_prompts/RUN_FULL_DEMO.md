You are rehearsing the 5-minute AgentHack demo for DeltaOps.

Follow `docs/demo_script.md` timing exactly.

## Pre-flight

```bash
npm run start &
python -m agents.case_runner.main
python scripts/codex_workflow.py --list
```

## Demo sequence (Codex segment 1:45–2:50)

1. Show Maestro case `DOP-2026-001` — obligations + impact (CustomerOnboardingBot, KYC_Agent)
2. Open `codex_prompts/PATCH_KYC_POLICY.md` in Codex — **show prompt on screen**
3. Codex patches `rules/kyc_policy.yaml` + tests
4. Run `python -m pytest -q tests/test_kyc_policy.py`
5. Show `outputs/codex_patch_summary.md` and `outputs/DOP-2026-001/codex_workflow.json`

## Post-Codex

- Human review approve → Staged → Audit pack
- Show `outputs/audit_evidence_pack.md`
- Mention `uip skills install --agent codex --local`

Record evidence per `codex_prompts/EVIDENCE_CAPTURE.md`.