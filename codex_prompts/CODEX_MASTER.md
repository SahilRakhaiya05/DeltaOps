# Codex Master Playbook — DeltaOps

**UiPath AgentHack 2026 · Track 1 · Maestro Case · Coding Agent Bonus**

## One-line mission

Turn a policy change into a tested automation patch inside a governed Maestro Case — with verifiable Codex evidence.

## Setup (60 seconds)

```bash
npm run setup
npm install -g @uipath/cli
uip login
uip skills install --agent codex --local
uip skills install --agent cursor --local
python scripts/verify_uipath_cli.py
```

## Prompt catalog

| ID | File | Use when |
|---|---|---|
| `patch_kyc` | `PATCH_KYC_POLICY.md` | **Primary demo** — banking KYC |
| `banking_kyc` … `security_access` | `domains/*.md` | Universal domain patch |
| `build_maestro` | `BUILD_MAESTRO_CASE.md` | Update caseplan.json |
| `deploy_solution` | `DEPLOY_SOLUTION.md` | Pack/publish solution |
| `verify_submission` | `VERIFY_SUBMISSION.md` | Pre-Devpost checklist |
| `run_full_demo` | `RUN_FULL_DEMO.md` | 5-minute video rehearsal |
| `evidence_capture` | `EVIDENCE_CAPTURE.md` | Screenshots + artifacts |

Machine-readable list: `codex_prompts/prompts.json`

## Standard patch workflow

1. Open prompt (e.g. `PATCH_KYC_POLICY.md`) in Codex
2. Codex patches `rules/` + `tests/` only
3. Run `python -m pytest -q`
4. Run `python scripts/codex_workflow.py --case-id DOP-2026-001`
5. Update `outputs/codex_patch_summary.md`
6. Capture terminal screenshot for demo video

## Allowed directories

```
rules/
tests/
agents/validation_agent/
agents/impact_agent/
outputs/
uipath/maestro/caseplan.json   (Maestro prompt only)
```

**Never modify:** `.uipath/`, secrets, production credentials.

## UiPath skills map

| Skill | Codex uses for |
|---|---|
| `uipath-maestro-case` | caseplan.json, stages, CMMN rules |
| `uipath-api-workflow` | api-workflows/*.json |
| `uipath-agents` | agents/, coded-agents/ |
| `uipath-platform` | orchestrator/assets/ |
| `uipath-human-in-the-loop` | action-apps/ |
| `uipath-solution` | solution pack/publish |

## Evidence artifacts (judges)

| Artifact | Path |
|---|---|
| Patch summary | `outputs/codex_patch_summary.md` |
| Workflow JSON | `outputs/DOP-2026-001/codex_workflow.json` |
| CLI status | `outputs/uipath_cli_status.json` |
| Test report | `outputs/test_report.json` |
| Coding evidence doc | `docs/coding_agent_evidence.md` |
| Git diff (optional) | `outputs/DOP-2026-001/codex_diff_stat.txt` |

## npm scripts

```bash
npm run codex:prompts      # list all prompts
npm run codex:workflow     # run evidence workflow
npm run codex:generate     # regenerate domain prompts
npm run verify             # UiPath CLI check
npm test                   # full pytest
```

## Official docs

- [Coding agents CLI](https://docs.uipath.com/uipath-cli/standalone/latest/user-guide/coding-agents)
- [Maestro Case](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/introduction-to-maestro-case)
- [Coded agents](https://docs.uipath.com/agents/automation-cloud/latest/user-guide/about-coded-agents)
- [UiPath Skills](https://github.com/UiPath/skills)