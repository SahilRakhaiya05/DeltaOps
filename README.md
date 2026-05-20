# DeltaOps

### Change happened Friday. Bots updated Monday. Audit trail included.

**UiPath AgentHack 2026 — Track 1: Maestro Case**  
**Universal enterprise change-remediation system — Maestro Case + coded agents + `uip` skills**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![UiPath CLI](https://img.shields.io/badge/@uipath%2Fcli-ready-00C4A0)](https://www.npmjs.com/package/@uipath/cli)
[![Skills](https://img.shields.io/badge/UiPath%20Skills-integrated-FA4616)](https://github.com/UiPath/skills)

## The problem we solve

Enterprise automations encode policies, regulations, and SOPs in rules, configs, and workflows. When those requirements change, teams spend weeks manually patching bots, writing tests, getting approvals, and collecting audit evidence. **DeltaOps closes that gap in one governed Maestro Case.**

## Why this wins AgentHack

| Differentiator | DeltaOps |
|---|---|
| **Universal change-remediation** | 8 domains — KYC, credit, procurement, HR, tax, insurance, healthcare, security |
| **UiPath for Coding Agents** | `uip skills install` + AGENTS.md + Cursor rules + evidence workflow |
| **Maestro Case** | Full `caseplan.json` — 9 stages, CMMN rules, secondary stages, SLAs |
| **Coded + low-code + Codex** | Python agents + Agent Builder prompts + live patch demo |
| **Working product** | Dashboard, API, Docker, 77 tests, 14 Codex prompts, solution package |
| **Viral hook** | "Change → patch → proof" in under 60 seconds locally |

## One-command setup

```bash
npm run setup          # installs @uipath/cli, skills, Python deps
uip login              # authenticate to Automation Cloud (when Labs access arrives)
npm run start          # dashboard at http://localhost:8000
```

## Codex + Coding Agents (bonus points)

```bash
npm run codex:generate     # 8 domain prompts + manifest
npm run codex:prompts      # list 14 prompts
npm run codex:workflow     # pytest + solution validate + evidence JSON
npm run verify             # UiPath CLI status
```

**Master playbook:** [codex_prompts/CODEX_MASTER.md](codex_prompts/CODEX_MASTER.md)  
**Dashboard:** open **Codex** tab at http://localhost:8000

```bash
npm install -g @uipath/cli
uip login
uip skills install --agent cursor --local
uip skills install --agent codex --local
python -m agents.uipath_cli_agent.main
```

| Resource | Link |
|---|---|
| UiPath CLI docs | [Coding Agents Guide](https://docs.uipath.com/uipath-cli/standalone/latest/user-guide/coding-agents) |
| npm package | [@uipath/cli](https://www.npmjs.com/package/@uipath/cli) |
| Skills repo | [github.com/UiPath/skills](https://github.com/UiPath/skills) |
| AgentHack resources | [devpost.com/resources](https://uipath-agenthack.devpost.com/resources) |

Full guide: [docs/uipath_coding_agents_guide.md](docs/uipath_coding_agents_guide.md)

## Skills used

| Skill | Artifact |
|---|---|
| `uipath-maestro-case` | [uipath/maestro/caseplan.json](uipath/maestro/caseplan.json) |
| `uipath-api-workflow` | [uipath/api-workflows/](uipath/api-workflows/) |
| `uipath-agents` | [agents/](agents/) Python coded agents |
| `uipath-platform` | [orchestrator/assets/](orchestrator/assets/) |
| `uipath-human-in-the-loop` | Human review in dashboard + case engine |
| `uipath-solution` | [uipath/solution/DeltaOps.uipx/](uipath/solution/DeltaOps.uipx/) |

## Architecture

```text
Enterprise Change → Maestro Case (caseplan.json)
    → Agent Builder (intake, obligations, risk, audit)
    → Coded Agents (impact, validation) via API Workflows
    → Codex/Cursor (uip skills) patches rules + tests
    → Human review (exception-only)
    → Orchestrator staging + audit pack
```

## Universal — all 8 domains

```bash
npm run universal:list    # list domains
npm run universal         # run all 8 demo cases
```

| Domain | Bot |
|---|---|
| 🏦 Banking KYC | CustomerOnboardingBot |
| 💳 Credit | LoanDecisionBot |
| 📦 Procurement | ProcurementApprovalBot |
| 👥 HR | EmployeeOnboardingBot |
| 🧾 Tax/GST | GSTComplianceBot |
| 🛡️ Insurance | ClaimsSettlementBot |
| 🏥 Healthcare | PriorAuthAgent |
| 🔐 Security | AccessProvisioningBot |

See [docs/UNIVERSAL_PRODUCT.md](docs/UNIVERSAL_PRODUCT.md).

## Quick demo

```bash
# Full KYC case in one command
python -m agents.case_runner.main

# Web dashboard
npm run start
# → http://localhost:8000

# Tests
npm run test

# Submission verify
npm run submission:verify

# Deploy to Cloud (after uip login)
uip solution pack uipath/solution/DeltaOps.uipx
uip solution publish
```

## Official UiPath alignment

[docs/UIPATH_OFFICIAL_ALIGNMENT.md](docs/UIPATH_OFFICIAL_ALIGNMENT.md) | [docs/AGENTHACK_RESOURCES_MAP.md](docs/AGENTHACK_RESOURCES_MAP.md)

## UiPath components

| Component | Role |
|---|---|
| **Maestro Case** | 9 primary stages + 3 secondary + CMMN rules + SLAs |
| **Agent Builder** | 5 agent prompts in `agent_builder_prompts/` |
| **Coded Agents** | `uipath/coded-agents/` (Orchestrator `.nupkg`) + `agents/` |
| **API Workflows** | JSON workflows + FastAPI bridge |
| **Data Fabric** | 5 entity schemas |
| **Orchestrator** | Asset updates, queues |
| **Human Tasks** | Action App form — Compliance Lead approval |
| **UiPath for Coding Agents** | `uip` CLI + skills for Codex/Cursor |

**Agent type:** Low-code + coded + external coding agent (all three).

## AgentHack submission

**Quick start:** [SUBMIT.md](SUBMIT.md) | **Verify:** `npm run submission:verify`

| Deliverable | File |
|---|---|
| All Devpost resources mapped | [docs/AGENTHACK_RESOURCES_MAP.md](docs/AGENTHACK_RESOURCES_MAP.md) |
| No Labs yet? | [docs/NO_LABS_SUBMISSION_GUIDE.md](docs/NO_LABS_SUBMISSION_GUIDE.md) |
| When Labs arrive | [docs/LABS_IMPORT_PLAYBOOK.md](docs/LABS_IMPORT_PLAYBOOK.md) |
| Devpost copy/paste | [docs/devpost_submission_draft.md](docs/devpost_submission_draft.md) |
| Presentation | [docs/DeltaOps_Presentation.pptx](docs/DeltaOps_Presentation.pptx) |

**Request Labs:** [UiPath Labs form](https://forms.office.com/e/uZBc5TezXA)

**Deadline:** June 29, 2026 @ 11:45pm EDT

## Docker

```bash
docker-compose up --build
```

## License

MIT — UiPath platform components under separate UiPath license terms.