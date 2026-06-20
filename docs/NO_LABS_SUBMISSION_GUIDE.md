# Submit Without UiPath Labs Access (Yet)

You can submit a **complete, judge-ready** AgentHack entry before Labs access arrives. This guide is honest and aligned with [official rules](https://uipath-agenthack.devpost.com/rules).

## What judges need (you can deliver now)

| Requirement | Without Labs | How |
|---|---|---|
| Working software | ✅ | Local dashboard + case engine + 73 tests |
| Public GitHub + MIT | ✅ | Push repo with `LICENSE` visible in About |
| README with setup | ✅ | `README.md` + `SUBMIT.md` |
| Demo video ≤ 5 min | ✅ | Record local demo — see `demo_script_no_labs.md` |
| Presentation deck | ✅ | `docs/DeltaOps_Presentation.pptx` |
| UiPath components listed | ✅ | Maestro caseplan, API workflows, coded agents, Agent Builder prompts |
| Coding agent bonus | ✅ | Codex prompts + evidence workflow |

## What requires Labs (do when access arrives)

| Item | Playbook |
|---|---|
| Run on Automation Cloud | [LABS_IMPORT_PLAYBOOK.md](LABS_IMPORT_PLAYBOOK.md) |
| Publish Maestro Case | Import `uipath/maestro/caseplan.json` in Studio Web |
| Deploy coded agents | `uip agent pack uipath/coded-agents` |
| `uip login` + skills | `npm run setup` |

**Important:** Request Labs access now via [this form](https://forms.office.com/e/uZBc5TezXA). Access typically arrives within 3 business days. Import takes ~30 minutes using our playbook.

## Video strategy (no Labs)

Show these **running locally** — judges are not required to test Cloud ([rules §4](https://uipath-agenthack.devpost.com/rules)):

1. **Dashboard** `http://localhost:8000` — cases, domains, Codex tab, human review
2. **Case runner** — `python -m agents.case_runner.main` → full lifecycle
3. **caseplan.json** — 9 stages, CMMN rules, secondary stages (screen share)
4. **Codex live patch** — `codex_prompts/PATCH_KYC_POLICY.md` + pytest pass
5. **Architecture slide** — Maestro orchestrates; FastAPI bridge maps to Cloud API Workflows

Say in video: *"UiPath Labs access pending — full Cloud import playbook included; local bridge mirrors API Workflow endpoints."*

## Devpost description snippet

> DeltaOps orchestrates policy-to-automation remediation via Maestro Case. The repository includes a production-ready caseplan (9 stages + CMMN rules), 5 Agent Builder prompts, coded agents, API Workflows, Action Center form spec, Data Fabric entities, and Codex integration with 14 prompts. Judges can run locally in under 2 minutes (`npm run setup && npm run start`). Cloud deployment playbook included for Automation Cloud import when Labs access is active.

## Pre-submit checklist (no Labs)

```bash
npm run submission:verify   # all artifacts + tests
npm run test                # 73 tests
npm run start               # screenshot dashboard
python -m agents.case_runner.main
npm run codex:workflow
```

## Screenshots to attach on Devpost

Capture these from the running dashboard:

| # | Screen | File suggestion |
|---|---|---|
| 1 | Dashboard with cases | `docs/screenshots/01_dashboard.png` |
| 2 | Case detail — impact + obligations | `docs/screenshots/02_case_detail.png` |
| 3 | Human review panel | `docs/screenshots/03_human_review.png` |
| 4 | Domains gallery (8 domains) | `docs/screenshots/04_domains.png` |
| 5 | Codex prompts tab | `docs/screenshots/05_codex.png` |
| 6 | Terminal — pytest passing | `docs/screenshots/06_pytest.png` |

See `docs/screenshots/README.md` for capture commands.

## After Labs access arrives

1. Follow [LABS_IMPORT_PLAYBOOK.md](LABS_IMPORT_PLAYBOOK.md) (30 min)
2. Re-record 30 seconds of Cloud Maestro Case (optional video update if before deadline)
3. Run `uip solution publish` and note folder URL in README