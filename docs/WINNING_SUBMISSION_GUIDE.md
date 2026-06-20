# How to Win UiPath AgentHack with DeltaOps

**Deadline:** June 29, 2026 @ 11:45pm EDT

## Why DeltaOps wins

| Judging criterion | Our edge |
|---|---|
| Business Impact | Real KYC compliance pain — policy changes faster than bots update |
| Platform Usage | Maestro Case + Agent Builder + API Workflows + coded agents + **uip skills** |
| Technical Execution | 9-stage engine, CMMN rules, human review, retry loops, 77+ tests, Docker |
| Completeness | Dashboard, solution package, caseplan.json, presentation, SUBMIT.md, Labs playbook |
| Creativity | Policy → code remediation (not another invoice bot) |
| Presentation | "Codex patches live" moment + dashboard + Maestro Case |
| **BONUS: Coding Agents** | `uip skills install` + AGENTS.md + workflow evidence |

## The viral one-liner

> **"Policy changed Friday. Bot updated Monday. Audit trail included."**

## 5-minute demo script (winning flow)

| Time | Show | Say |
|---|---|---|
| 0:00 | Problem slide | "Policies change weekly. Automations don't." |
| 0:30 | Dashboard http://localhost:8000 | "DeltaOps opens a Maestro Case instantly" |
| 1:00 | Obligations + impact | "Two bots impacted — CustomerOnboardingBot, KYC_Agent" |
| 1:45 | **Codex/Cursor terminal** | "Coding agent patches rules with uip skills installed" |
| 2:30 | pytest 4/4 pass | "Validation proves the change" |
| 3:00 | Human review screen | "High risk → one human approval, not every case" |
| 3:30 | Maestro Case in Cloud | "UiPath orchestrates the full lifecycle" |
| 4:00 | Orchestrator assets + Jira | "Staged with audit evidence pack" |
| 4:30 | `outputs/audit_evidence_pack.md` | "From policy to patch to proof" |

## Submission checklist

- [ ] Run `npm run submission:verify`
- [ ] Register [Devpost](https://uipath-agenthack.devpost.com/register)
- [ ] UiPath Labs access [form](https://forms.office.com/e/uZBc5TezXA) — or [NO_LABS guide](NO_LABS_SUBMISSION_GUIDE.md)
- [ ] `npm run setup` + `uip login` + `uip skills install --local`
- [ ] Import `uipath/maestro/caseplan.json` to Maestro Case
- [ ] Record video ≤ 5 min showing **Cloud + coding agent**
- [ ] Public GitHub with MIT license visible
- [ ] Upload presentation `docs/DeltaOps_Presentation.pptx`
- [ ] Devpost description from `docs/devpost_submission_draft.md`
- [ ] Product feedback form (optional $1,500): https://forms.office.com/e/KitjGLF5k1

## Commands judges can run

```bash
git clone <repo>
cd deltaops
npm run setup
npm run start
# Open http://localhost:8000
npm run test
npm run verify
npm run solution:validate
```

## Evidence files for bonus points

| File | Proves |
|---|---|
| `AGENTS.md` | Codex/Cursor project instructions |
| `outputs/uipath_cli_status.json` | CLI + skills verification |
| `outputs/*/uipath_coding_agent_workflow.json` | Live uip command recording |
| `outputs/codex_patch_summary.md` | Files changed + test results |
| `.cursor/rules/deltaops.mdc` | Cursor skills integration |
| `uipath/maestro/caseplan.json` | Maestro Case authoring |

## Tagline options for Devpost

1. **DeltaOps** — From policy change to tested automation patch
2. The only case ops platform that **closes the policy-to-code gap**
3. Maestro Case + Codex = **governed automation remediation at speed**