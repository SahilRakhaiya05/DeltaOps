# UiPath AgentHack 2026 — Submission Checklist

Sources: [Resources](https://uipath-agenthack.devpost.com/resources) | [Rules](https://uipath-agenthack.devpost.com/rules)

**Verify everything:** `npm run submission:verify`

## Registration & access

- [ ] Register on [Devpost](https://uipath-agenthack.devpost.com/register)
- [ ] Request [UiPath Labs access](https://forms.office.com/e/uZBc5TezXA) (one team rep)
- [ ] Pick **Track 1: Maestro Case** only
- [ ] **No Labs yet?** Follow [NO_LABS_SUBMISSION_GUIDE.md](NO_LABS_SUBMISSION_GUIDE.md)

## Required submission items

| # | Requirement | Status | Location |
|---|---|---|---|
| 1 | Devpost page (title, track, description, screenshots) | Draft ready | `docs/devpost_submission_draft.md` |
| 2 | Demo video ≤ 5 min | **You record** | `docs/demo_script_no_labs.md` |
| 3 | Public GitHub + MIT license | Ready | `LICENSE`, `README.md`, `SUBMIT.md` |
| 4 | Solution on Automation Cloud | Playbook ready | `docs/LABS_IMPORT_PLAYBOOK.md` |
| 5 | Presentation deck | Ready | `docs/DeltaOps_Presentation.pptx` |

## README requirements (rules §4)

- [x] What the project does
- [x] Business problem
- [x] UiPath components list
- [x] Agent type (coded + low-code + both)
- [x] Setup instructions
- [x] Coding agent disclosure
- [x] MIT license

## Platform components (show in video)

- [x] Maestro Case — `uipath/maestro/caseplan.json`
- [x] Agent Builder — `agent_builder_prompts/` (5 agents)
- [x] Coded agents — `agents/` + `uipath/coded-agents/`
- [x] API Workflows — `uipath/api-workflows/` + FastAPI
- [x] Human approval — dashboard + Action App spec
- [x] Coding agent live patch — `codex_prompts/PATCH_KYC_POLICY.md`
- [x] Orchestrator assets — `orchestrator/assets/` (mock OK locally)

## Screenshots for Devpost gallery

- [ ] `docs/screenshots/01_dashboard.png` — see `docs/screenshots/README.md`
- [ ] `02_case_detail.png`
- [ ] `03_human_review.png`
- [ ] `04_domains.png`
- [ ] `05_codex.png`
- [ ] `06_pytest.png`

## Coding agent bonus evidence

- [x] `AGENTS.md`
- [x] `codex_prompts/` (14 prompts)
- [x] `outputs/codex_patch_summary.md`
- [x] `outputs/*/codex_workflow.json`
- [x] `.cursor/rules/deltaops.mdc`
- [x] `.codex/instructions.md`

## Resource alignment

- [x] All Devpost links mapped — `docs/AGENTHACK_RESOURCES_MAP.md`
- [x] UiPath docs aligned — `docs/UIPATH_OFFICIAL_ALIGNMENT.md`
- [x] Judging criteria — `docs/JUDGING_CRITERIA_ALIGNMENT.md`

## Optional awards

- [ ] Product feedback: [form](https://forms.office.com/e/KitjGLF5k1) + `PRODUCT_FEEDBACK_TEMPLATE.md`
- [ ] People's Choice — share Devpost link (July 3–30)

## Local verification

```bash
npm run submission:verify
npm run test
npm run start
python -m agents.case_runner.main
npm run codex:workflow
```

## Deadline

**June 29, 2026 @ 11:45pm EDT**