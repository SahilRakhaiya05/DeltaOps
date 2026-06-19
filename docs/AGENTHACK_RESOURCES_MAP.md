# AgentHack Resources — Complete Map

Every link from [uipath-agenthack.devpost.com/resources](https://uipath-agenthack.devpost.com/resources) mapped to DeltaOps artifacts.

## Registration & access

| Devpost resource | URL | DeltaOps artifact / action |
|---|---|---|
| Join hackathon | [Register](https://uipath-agenthack.devpost.com/register) | **You:** register before submit |
| UiPath Labs access | [Lab form](https://forms.office.com/e/uZBc5TezXA) | **You:** one team rep submits; then follow [LABS_IMPORT_PLAYBOOK.md](LABS_IMPORT_PLAYBOOK.md) |
| No Labs yet? | — | [NO_LABS_SUBMISSION_GUIDE.md](NO_LABS_SUBMISSION_GUIDE.md) — submit with local bridge |

## Core platform (required in solution)

| Technology | Official docs | DeltaOps implementation |
|---|---|---|
| **Agent Builder** | [Building an agent](https://docs.uipath.com/agents/automation-cloud/latest/user-guide/building-an-agent-in-studio-web) | `agent_builder_prompts/*.md` (5 agents) |
| **Maestro Case** | [Maestro docs](https://docs.uipath.com/maestro) | `uipath/maestro/caseplan.json` |
| Maestro Case intro | [Introducing Maestro Case](https://www.uipath.com/blog/product-and-updates/introducing-maestro-case-new-uipath-capability) | KYC remediation scenario |
| Maestro user guide | [Process apps](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/process-apps) | Case App config in caseplan |
| Use case explorer | [Maestro Use Case Explorer](https://maestro-use-case.azurewebsites.net/) | KYC/AML remediation pattern |
| **API Workflows** | [About API Workflows](https://docs.uipath.com/studio-web/automation-cloud/latest/user-guide/about-api-workflows) | `uipath/api-workflows/*.json` |
| API automation | [API automation platform](https://www.uipath.com/platform/agentic-automation/rpa-and-api/api-automation/api-workflows) | FastAPI bridge `api/main.py` |
| **Coded Agents** | [About coded agents](https://docs.uipath.com/agents/automation-cloud/latest/user-guide/about-coded-agents) | `uipath/coded-agents/` + `agents/` |
| Python SDK | [uipath-python](https://github.com/UiPath/uipath-python) | `uipath/coded-agents/pyproject.toml` |

## UiPath for Coding Agents (bonus points)

| Resource | URL | DeltaOps artifact |
|---|---|---|
| Coding agents CLI | [uipath-cli coding agents](https://docs.uipath.com/uipath-cli/standalone/latest/user-guide/coding-agents) | `AGENTS.md`, `package.json` |
| Platform page | [Coding agents for enterprise](https://www.uipath.com/developers/coding-agents) | README + evidence docs |
| Forum | [Coding agents ready for RPA](https://forum.uipath.com/t/coding-agents-are-ready-for-rpa-bring-your-own-agent-to-uipath-studio/5742892) | Referenced in README |
| npm CLI | [@uipath/cli](https://www.npmjs.com/package/@uipath/cli) | `npm run setup` |
| Skills repo | [UiPath/skills](https://github.com/UiPath/skills) | 6 skills integrated |
| Vibe coding intro | [Community event](https://community.uipath.com/events/details/uipath-amsterdam-presents-coding-agents-with-uipath-a-practical-introduction-to-vibe-coding/cohost-amsterdam/) | `codex_prompts/CODEX_MASTER.md` |

## Document Understanding (optional — Track 1 intake)

| Resource | URL | DeltaOps note |
|---|---|---|
| Document Understanding | [docs.uipath.com/document-understanding](https://docs.uipath.com/document-understanding) | Intake stage accepts PDF/email text; `source_type: upload` in case engine |
| IDP overview | [Intelligent document processing](https://www.uipath.com/ai/intelligent-document-processing) | Future: OCR policy PDFs at intake |

## External agent frameworks (encouraged)

| Framework | URL | DeltaOps usage |
|---|---|---|
| LangChain | [langchain.com](https://www.langchain.com/) | Compatible via coded agent SDK extensions |
| CrewAI | [crewai.com](https://docs.crewai.com/) | External agents in caseplan `ExternalAgent` task type |
| AutoGen | [autogen](https://microsoft.github.io/autogen/) | Codex/Cursor as external coding agents |
| **Our external agents** | — | Codex, Cursor, Claude, Gemini in patch stage |

## Learning resources

| Resource | URL | When to use |
|---|---|---|
| UiPath Academy | [academy.uipath.com](https://academy.uipath.com/learning-paths?sort=-date) | Pre-hackathon learning |
| Studio Web basics | [Getting started](https://docs.uipath.com/studio-web/docs/getting-started) | Labs import |
| Agent Builder start | [Getting started](https://docs.uipath.com/agent-builder/docs/getting-started) | Create agents in Cloud |
| TypeScript SDK | [uipath-typescript](https://uipath.github.io/uipath-typescript/) | Custom Case App (future) |
| UiPath GitHub | [github.com/UiPath](https://github.com/UiPath) | SDK references |
| Inspiration hub | [AgentHack resources](https://community.uipath.com/agenthack-resources/) | Ideas reference |

## Webinars (recommended viewing)

| Session | Link |
|---|---|
| Winner overview & best practices | [Community event](https://community.uipath.com/events/details/uipath-new-york-presents-uipath-agenthack-winner-overview-and-best-practices-2026/) |
| Overview & participation guide | [Community event](https://community.uipath.com/events/details/uipath-emeaapac-virtual-events-presents-uipath-agenthack-2026-overview-and-participation-guide/) |
| Office hours | [Community event](https://community.uipath.com/events/details/uipath-new-york-presents-uipath-agenthack-office-hour-for-questions-and-support-2026/) |
| Maestro Case connector corner | [June 23](https://community.uipath.com/events/details/uipath-phoenix-presents-connector-corners-uipath-maestro-enterprise-orchestration-with-case-management/) |
| Coding agents Dev Dive | [June 25](https://community.uipath.com/events/details/uipath-americas-virtual-events-presents-dev-dives-troubleshoot-any-automation-failure-with-uipath-for-coding-agents/) |

## Submission requirements (from rules)

| Requirement | DeltaOps deliverable |
|---|---|
| Track 1 Maestro Case | `uipath/maestro/caseplan.json` |
| Run on Automation Cloud | [LABS_IMPORT_PLAYBOOK.md](LABS_IMPORT_PLAYBOOK.md) — 30 min when Labs arrive |
| Public GitHub + MIT | `LICENSE`, `README.md` |
| README: problem, components, agent type, setup | `README.md` ✓ |
| Demo video ≤ 5 min | [demo_script.md](demo_script.md) + [demo_script_no_labs.md](demo_script_no_labs.md) |
| Presentation deck | `docs/DeltaOps_Presentation.pptx` |
| Deck template | [bit.ly/3R0MsHU](https://bit.ly/3R0MsHU) |
| Coding agents bonus | `codex_prompts/`, `docs/coding_agent_evidence.md` |
| Product feedback ($1,500) | [PRODUCT_FEEDBACK_TEMPLATE.md](PRODUCT_FEEDBACK_TEMPLATE.md) |

## One-command verification

```bash
npm run submission:verify
```