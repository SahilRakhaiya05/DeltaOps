# Codex / Cursor / Claude / Gemini — Start Here

**Master playbook:** [CODEX_MASTER.md](CODEX_MASTER.md)  
**Prompt catalog:** [prompts.json](prompts.json) (14 prompts — 8 domains + 6 workflows)

## One-command setup

```bash
npm run setup
npm run codex:generate    # regenerate domain prompts
npm run codex:workflow    # record evidence + run tests
```

## UiPath for Coding Agents setup

```bash
npm install -g @uipath/cli
uip login
uip skills install --agent cursor --local
uip skills install --agent codex --local
python scripts/verify_uipath_cli.py
```

Resources:
- https://docs.uipath.com/uipath-cli/standalone/latest/user-guide/coding-agents
- https://www.npmjs.com/package/@uipath/cli
- https://github.com/UiPath/skills

If CLI is unavailable, document the skip in `outputs/codex_patch_summary.md` (do not fake output).

## Live demo flow (KYC — primary)

1. `python -m agents.case_runner.main` → case `DOP-2026-001`
2. Codex with `PATCH_KYC_POLICY.md` (show prompt on video 1:45–2:50)
3. `python scripts/codex_workflow.py --case-id DOP-2026-001`
4. Capture evidence per `EVIDENCE_CAPTURE.md`

## Universal domains (all 8)

| Domain | Codex prompt |
|---|---|
| Banking KYC | `domains/banking_kyc.md` or `PATCH_KYC_POLICY.md` |
| Credit | `domains/banking_credit.md` |
| Procurement | `domains/procurement.md` |
| HR | `domains/hr.md` |
| Tax/GST | `domains/tax_gst.md` |
| Insurance | `domains/insurance_claims.md` |
| Healthcare | `domains/healthcare_prior_auth.md` |
| Security | `domains/security_access.md` |

## Allowed patch directories

- `rules/`
- `tests/`
- `agents/validation_agent/`
- `agents/impact_agent/`
- `outputs/`

## Evidence checklist

- [ ] Codex prompt visible in demo video (1:45–2:50)
- [ ] `outputs/DOP-2026-001/codex_workflow.json` exists
- [ ] Files changed listed in `outputs/codex_patch_summary.md`
- [ ] `npm test` passes (67+ tests)
- [ ] `docs/coding_agent_evidence.md` updated