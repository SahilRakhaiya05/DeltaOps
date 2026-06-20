# Devpost Submission — Copy/Paste Ready

**Paste sections below into [Devpost submission form](https://uipath-agenthack.devpost.com/).**

---

## Project Title

**DeltaOps: Universal Enterprise Change-Remediation with Maestro Case**

## Track

**Track 1: UiPath Maestro Case**

## Short Description (~200 words)

Enterprise automations encode policies, regulations, and SOPs in rules, configs, and workflows. When requirements change across KYC, tax, procurement, HR, or security domains, teams spend weeks manually patching bots, writing tests, getting approvals, and collecting audit evidence.

**DeltaOps** is a universal enterprise change-remediation system that closes that gap in one governed Maestro Case:

1. **Intake** policy change (email/API/upload)
2. **Extract obligations** with Agent Builder
3. **Map impact** to automations via coded agent
4. **Plan remediation** and **patch rules** with Codex/Cursor (`uip skills`)
5. **Validate** with pytest regression tests
6. **Route by risk** — auto-stage low risk; **one human approval** for high risk
7. **Stage to Orchestrator** and **close with audit pack**

Built for compliance operations and automation COE teams. Supports **8 policy domains** (KYC, credit, procurement, HR, tax, insurance, healthcare, security) on one platform.

**Agent type:** Low-code (Agent Builder) + coded agents (Python SDK) + external coding agents (Codex/Cursor).

Judges can run locally in 2 minutes: `npm run setup && npm run start` → http://localhost:8000

Cloud import playbook included for Automation Cloud (UiPath Labs).

## Long Description / Features

### Business problem

Policies change faster than automations update → audit risk, manual delays, poor traceability.

### How it works

| Stage | UiPath component | Implementation |
|---|---|---|
| Intake | Agent Builder | Change Intake Agent |
| Understand | Agent Builder | Obligation Extraction |
| Map Impact | Coded Agent + API Workflow | Python impact agent |
| Plan | Agent Builder | Remediation Planner |
| Patch | External coding agent | Codex + `uip skills` |
| Validate | Coded Agent + API Workflow | pytest validation |
| Govern | Agent Builder + Human Action | Risk router + Compliance Lead |
| Deploy | API Workflow | Orchestrator staging |
| Audit | Agent Builder | Evidence pack |

### Exception handling

- **Validation rework** secondary stage (retry patch, max 2)
- **Rejected** and **Escalated** secondary stages
- **7 CMMN rules** (WHEN/IF/ACTION)
- Case + stage SLAs

### UiPath components used

- Maestro Case (9 primary + 3 secondary stages)
- Agent Builder (5 agents)
- Coded Agents (`uipath/coded-agents/` → Orchestrator .nupkg)
- API Workflows (3 workflows + FastAPI bridge)
- Action Center (human review form spec)
- Data Fabric (5 entity schemas)
- Orchestrator (assets + queues)
- **UiPath for Coding Agents** — `@uipath/cli`, 6 skills, 14 Codex prompts

### Coding agent disclosure

Built with Grok Build (Cursor) + Codex live demo. Evidence: `docs/coding_agent_evidence.md`, `outputs/codex_patch_summary.md`, `npm run codex:workflow`.

### Setup for judges

```bash
git clone <repo-url>
cd deltaops
npm run setup
npm run start
# http://localhost:8000
npm run test
python -m agents.case_runner.main
```

### Labs / Cloud note

UiPath Labs access: [request form](https://forms.office.com/e/uZBc5TezXA). Full 30-minute import: `docs/LABS_IMPORT_PLAYBOOK.md`. Local API bridge mirrors Cloud API Workflow endpoints.

## Links to include

| Item | Value |
|---|---|
| GitHub | (your public repo URL) |
| Demo video | (YouTube/Vimeo ≤ 5 min) |
| Presentation | `docs/DeltaOps_Presentation.pptx` or Drive link (public) |
| Deck template | https://bit.ly/3R0MsHU |
| Labs form | https://forms.office.com/e/uZBc5TezXA |
| Resources map | `docs/AGENTHACK_RESOURCES_MAP.md` |

## Optional — Product Feedback ($1,500)

https://forms.office.com/e/KitjGLF5k1 — see `docs/PRODUCT_FEEDBACK_TEMPLATE.md`

## Judging alignment

See `docs/JUDGING_CRITERIA_ALIGNMENT.md` for evidence mapped to all 5 criteria + coding agent bonus.