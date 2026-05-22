# DeltaOps — Agent Instructions

You are working on **DeltaOps**, a UiPath AgentHack 2026 **Track 1: Maestro Case** submission.

**Tagline:** Universal enterprise change-remediation — change happened Friday, bots updated Monday.

## Mission

Convert enterprise policy, regulation, and SOP changes into tested automation updates, governed by UiPath Maestro Case and accelerated by coding agents (Codex, Cursor, Claude Code, Gemini CLI).

## Primary demo scenario

Banking KYC policy update → impacts `CustomerOnboardingBot` and `KYC_Agent` → patches `rules/kyc_policy.yaml` → validates with pytest → human approval → stages to Orchestrator → audit pack.

## UiPath CLI (`uip`) — use these skills

```bash
npm install -g @uipath/cli
uip login
uip skills install --agent cursor --local
```

| Skill | Use when |
|---|---|
| `uipath-maestro-case` | Authoring/updating `uipath/maestro/caseplan.json` |
| `uipath-api-workflow` | Editing `uipath/api-workflows/*.json` |
| `uipath-agents` | Python coded agents in `agents/` |
| `uipath-platform` | Orchestrator assets, queues, deployment |
| `uipath-human-in-the-loop` | Human review task design |
| `uipath-solution` | `uip solution pack/publish/deploy` |

## Allowed patch directories

- `rules/`
- `tests/`
- `agents/validation_agent/`
- `agents/impact_agent/`
- `outputs/`
- `uipath/`

Do NOT modify production secrets or `.uipath/` credentials.

## Run locally

```bash
pip install -r requirements.txt
npm run start          # dashboard at http://localhost:8000
python -m pytest -q
python -m agents.case_runner.main
npm run verify         # UiPath CLI evidence check
```

## Architecture

- `core/case_engine.py` — 9-stage Maestro lifecycle
- `api/main.py` — FastAPI bridge for API Workflows
- `agents/*` — Python coded agents (local dev)
- `uipath/coded-agents/` — Orchestrator-deployable coded agents
- `uipath/maestro/caseplan.json` — Maestro Case (CMMN rules, SLAs, secondary stages)
- `uipath/data-fabric/entities/` — Data Service entity schemas
- `uipath/action-apps/` — Action Center human review forms
- `uipath/solution/` — UiPath solution package
- `web/static/` — Operations dashboard
- `docs/AGENTHACK_RESOURCES_MAP.md` — Devpost resources alignment
- `docs/UIPATH_OFFICIAL_ALIGNMENT.md` — docs.uipath.com mapping

## Codex / coding agents

- Master playbook: `codex_prompts/CODEX_MASTER.md`
- Evidence workflow: `npm run codex:workflow`

## After every code change

1. Add/update tests in `tests/`
2. Run `python -m pytest -q`
3. Update `outputs/codex_patch_summary.md` if rules/tests changed
4. Run `npm run codex:workflow` for demo evidence
5. Run `npm run verify` if UiPath CLI is available

## Hackathon bonus points

Show in demo video: coding agent using `uip skills` + patching files + running tests + Maestro Case on Automation Cloud.