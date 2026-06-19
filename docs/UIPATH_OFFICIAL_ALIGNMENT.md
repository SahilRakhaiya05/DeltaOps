# UiPath Official Platform Alignment

DeltaOps maps every submission artifact to [docs.uipath.com](https://docs.uipath.com/) concepts for **AgentHack 2026 — Track 1: Maestro Case**.

## Platform map

| Official concept | UiPath docs | DeltaOps artifact |
|---|---|---|
| **Maestro Case** | [Introduction](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/introduction-to-maestro-case) | `uipath/maestro/caseplan.json` |
| **Primary stages** | [Model primary/secondary stages](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/how-to-model-primary-secondary-stages) | 9 stages: Intake → Audit |
| **Secondary stages** | Same | `validation_rework`, `rejected_closure`, `escalated_review` |
| **CMMN rules (WHEN/IF/ACTION)** | [Core concepts — Rules](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/introduction-to-maestro-case#rules) | `caseplan.json` → `cmmnRules` |
| **Case entity** | [Case entity](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/introduction-to-maestro-case#case-entity) | `uipath/data-fabric/entities/PolicyChangeCase.json` |
| **Data Fabric / Data Service** | [About Data Service](https://docs.uipath.com/data-service/automation-cloud/latest/user-guide/about-data-service) | `uipath/data-fabric/entities/*.json` |
| **Task types** | [Task types](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/introduction-to-maestro-case#task-types) | AI Agent, API Workflow, Human Action, External Agent |
| **SLAs & escalation** | [SLAs](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/how-to-set-slas-and-automated-escalation-rules) | `caseplan.json` → `slas` |
| **Case App** | [Case App](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/maestro-case-management-component-dictionary) | Dashboard at `web/static/` + out-of-box Case App config |
| **Coded agents** | [About coded agents](https://docs.uipath.com/agents/automation-cloud/latest/user-guide/about-coded-agents) | `uipath/coded-agents/` + `agents/` |
| **API Workflows** | [API workflows](https://docs.uipath.com/api-workflows/automation-cloud/latest/user-guide/introduction) | `uipath/api-workflows/*.json` |
| **Human tasks / HITL** | [Action Center](https://docs.uipath.com/action-center/automation-cloud/latest/user-guide/introduction) | `uipath/action-apps/compliance_review_form.json` |
| **Orchestrator assets** | [Assets](https://docs.uipath.com/orchestrator/automation-cloud/latest/user-guide/about-assets) | `orchestrator/assets/*.json` |
| **UiPath for Coding Agents** | [Coding agents CLI](https://docs.uipath.com/uipath-cli/standalone/latest/user-guide/coding-agents) | `AGENTS.md`, `uip skills`, `codex_prompts/` |
| **Solution package** | [Solutions](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/about-solutions) | `uipath/solution/DeltaOps.uipx/` |

## Lifecycle alignment

```text
CaseCreated
  → Intake (AI Agent)           → IntakeParsed
  → Understand Change (AI)      → ObligationsExtracted
  → Map Impact (API + Coded)    → ImpactMapped
  → Plan Remediation (AI)       → RemediationPlanned
  → Patch (External Agent)      → PatchGenerated
  → Validate (API + Coded)      → ValidationPassed | ValidationFailed → rework
  → Govern (AI + Human Action)→ HumanReviewRequired (risk ≥ 50)
  → Stage/Deploy (API Workflow) → Staged
  → Close with Audit (AI)       → Closed
```

### Exception paths (secondary stages)

| Stage | Trigger | Outcome |
|---|---|---|
| **Validation Rework** | `test_result.status == Failed` && `retry_count < 2` | Return-to-origin → Patch |
| **Rejected** | `approval_decision == Rejected` | Exit case |
| **Escalated Review** | `approval_decision == Escalated` or `risk_score >= 80` | CCO human task |

## Agentic-first design

Per [Maestro Case agentic-first](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/introduction-to-maestro-case#agentic-first-by-design):

- **Task workers:** Intake, Obligations, Remediation, Risk Router, Audit agents
- **Coded workers:** Impact + Validation (Python, deployable `.nupkg`)
- **External coding agents:** Codex/Cursor patch stage via `uip skills`
- **Case Manager:** `DeltaOps Case Manager` (metadata in caseplan)
- **Humans:** Compliance Lead approval only when `risk_score >= 50`

## Data model

| Entity | Fields | Local simulation |
|---|---|---|
| `PolicyChangeCase` | case_id, domain, status, risk_score | `data/cases/*.json` |
| `Obligation` | obligation_text, rule_type, severity | case payload `obligations[]` |
| `AffectedAutomation` | name, impact_reason | case payload `impacted_automations[]` |
| `PatchArtifact` | files_changed, coding_agent | `outputs/codex_patch_summary.md` |
| `TestRun` | status, passed, failed | `outputs/test_report.json` |

## Deploy checklist (Automation Cloud)

1. `uip login`
2. `uip skills install --local`
3. Import Data Fabric entities from `uipath/data-fabric/entities/`
4. Publish Maestro Case from `uipath/maestro/caseplan.json`
5. Deploy coded agents: `uip agent pack uipath/coded-agents`
6. Publish Action App from `uipath/action-apps/compliance_review_form.json`
7. `uip solution pack uipath/solution/DeltaOps.uipx`
8. `uip solution publish` → `uip solution deploy run`

## Local bridge

FastAPI at `api/main.py` mirrors API Workflow endpoints so Maestro stages can call `http://localhost:8000` during hackathon demo without Cloud dependency.