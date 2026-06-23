# Coding Agent Evidence

**Supported agents:** Codex, Cursor, Claude Code, Gemini CLI, Copilot  
**Primary build agent:** Grok Build (Cursor)  
**Live demo agent:** OpenAI Codex with `uip skills install --agent codex --local`

## What coding agents built

| Layer | Built by agent | Location |
|---|---|---|
| Case engine (9 stages) | Grok Build | `core/case_engine.py` |
| 8 universal domains | Grok Build | `core/domain_registry.py`, `rules/*.yaml` |
| Coded agents | Grok Build | `agents/`, `uipath/coded-agents/` |
| Maestro Case v2.1 | Grok Build | `uipath/maestro/caseplan.json` (CMMN + SLAs) |
| Codex prompt pack | Grok Build | `codex_prompts/` (14 prompts) |
| FastAPI + dashboard | Grok Build | `api/`, `web/static/` |
| Tests | Grok Build | `tests/` (70+ cases) |

## Codex prompt catalog (14)

```bash
npm run codex:prompts
```

| Category | Prompts |
|---|---|
| Primary demo | `PATCH_KYC_POLICY.md` |
| Universal (8) | `domains/banking_kyc.md` … `domains/security_access.md` |
| Platform | `BUILD_MAESTRO_CASE.md`, `DEPLOY_SOLUTION.md` |
| Submission | `VERIFY_SUBMISSION.md`, `RUN_FULL_DEMO.md`, `EVIDENCE_CAPTURE.md` |

Master guide: `codex_prompts/CODEX_MASTER.md`

## Evidence artifacts

| Artifact | Path |
|---|---|
| Patch summary | `outputs/codex_patch_summary.md` |
| Codex workflow JSON | `outputs/DOP-2026-001/codex_workflow.json` |
| UiPath CLI workflow | `outputs/DOP-2026-001/uipath_coding_agent_workflow.json` |
| CLI status | `outputs/uipath_cli_status.json` |
| Test report | `outputs/test_report.json` |
| Impact result | `outputs/impact_result.json` |
| Audit pack | `outputs/audit_evidence_pack.md` |
| Prompt manifest | `codex_prompts/prompts.json` |

## Record evidence (one command)

```bash
npm run codex:workflow
# or
python scripts/codex_workflow.py --case-id DOP-2026-001 --prompt-id patch_kyc
python scripts/verify_uipath_cli.py
npm test
```

## Live Codex demo (video 1:45–2:50)

1. Show `codex_prompts/PATCH_KYC_POLICY.md` on screen
2. Codex patches `rules/kyc_policy.yaml` + tests
3. Run `npm run codex:workflow`
4. Show passing pytest in terminal

## UiPath CLI commands

```bash
npm install -g @uipath/cli
uip login
uip skills install --agent codex --local
uip skills install --agent cursor --local
python scripts/verify_uipath_cli.py
uip solution pack uipath/solution/DeltaOps.uipx
```

## Honesty note

If `uip login` is unavailable locally, document the skip in `outputs/codex_patch_summary.md`. **Local pytest + rule patches + workflow JSON are still valid coding-agent evidence** for AgentHack judging.

## UiPath CLI verification (2026-06-29)

| Check | Status |
|---|---|
| `@uipath/cli` installed | True |
| `uip login` session | True |
| Skills installed locally | True |
| Solution `.uipx` | True |
| Status artifact | `outputs/uipath_cli_status.json` |

Install commands:
```bash
npm install -g @uipath/cli
npm run setup:maestro
uip login
```
