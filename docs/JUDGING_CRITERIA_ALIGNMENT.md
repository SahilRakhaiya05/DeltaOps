# Judging Criteria Alignment

Maps [AgentHack Phase 1 criteria](https://uipath-agenthack.devpost.com/rules) (1–5 scale each) to DeltaOps evidence.

## 1. Business Impact & Adoption Potential

| Evidence | Location |
|---|---|
| Real KYC compliance scenario | `sample_data/policy_change_examples/kyc_policy_update.txt` |
| 8 universal domains (not demo-only) | `core/domain_registry.py`, `npm run universal` |
| Production architecture | PRD, 9-stage engine, audit packs, Orchestrator assets |
| Viral hook | "Policy changed Friday. Bot updated Monday." |
| Regulated industry fit | Banking KYC, tax, insurance, healthcare |

**Pitch:** Compliance ops teams lose weeks per policy change. DeltaOps closes policy → patch → proof in one Maestro Case.

## 2. Platform Usage (coding agents = bonus)

| UiPath component | Depth | Artifact |
|---|---|---|
| Maestro Case | Deep | 9 primary + 3 secondary stages, 7 CMMN rules, SLAs |
| Agent Builder | Deep | 5 agent prompts with stage bindings |
| Coded agents | Deep | `agents/` + `uipath/coded-agents/` (Orchestrator .nupkg) |
| API Workflows | Deep | 3 JSON workflows + FastAPI bridge |
| Action Center / HITL | Deep | `compliance_review_form.json` |
| Data Fabric | Medium | 5 entity schemas |
| Orchestrator | Medium | Assets + queues |
| **Coding agents** | **Bonus** | 14 Codex prompts, `uip skills`, evidence workflow |
| External agents | Yes | Codex/Cursor/Claude/Gemini in patch stage |

## 3. Technical Execution, Feasibility & Versatility

| Capability | Proof |
|---|---|
| Exception paths | Secondary stages: rework, rejected, escalated |
| Retry loops | Validation failure → patch re-entry (max 2) |
| Human-in-the-loop | Risk-based — only high-risk cases |
| Multi-agent coordination | Intake → obligations → impact → patch → validate → govern |
| Failure handling | `ValidationFailed`, `HumanReviewRequired`, SLA breach rules |
| Tests | 73 pytest cases |
| Docker | `docker-compose.yml` |

## 4. Completeness of Delivery

| Deliverable | Status |
|---|---|
| Working prototype | `npm run start` + case runner |
| Public repo ready | MIT `LICENSE`, `README.md` |
| Demo video script | `demo_script.md`, `demo_script_no_labs.md` |
| Presentation | `DeltaOps_Presentation.pptx` |
| Setup instructions | `README.md`, `SUBMIT.md` |
| Cloud import plan | `LABS_IMPORT_PLAYBOOK.md` |

## 5. Creativity & Innovation

| Innovation | Why it matters |
|---|---|
| Policy-to-code remediation | Not another claims/invoice bot |
| Universal 8-domain platform | One engine, many policy types |
| Coding agent as Maestro stage | Governed patch with pytest proof |
| Local bridge pattern | FastAPI mirrors Cloud API Workflows |

## Phase 2 — Presentation (finalists)

Prepare from `docs/demo_script.md`:
- Problem → trigger → agents → Codex patch → human gate → audit
- Q&A: scalability (domain registry), security (allowed paths), Cloud import (playbook)