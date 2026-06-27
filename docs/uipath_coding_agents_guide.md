# UiPath for Coding Agents — DeltaOps Integration Guide

Official resources:
- [Using UiPath CLI with Coding Agents](https://docs.uipath.com/uipath-cli/standalone/latest/user-guide/coding-agents)
- [Enterprise Automation Platform for Coding Agents](https://www.uipath.com/developers/coding-agents)
- [@uipath/cli on npm](https://www.npmjs.com/package/@uipath/cli)
- [UiPath Skills Repository](https://github.com/UiPath/skills)
- [Forum: Coding agents ready for RPA](https://forum.uipath.com/t/coding-agents-are-ready-for-rpa-bring-your-own-agent-to-uipath-studio/5742892)

## One-command setup

```bash
npm run setup
```

Or manually:

```bash
npm install -g @uipath/cli
uip login
uip skills install --agent cursor --local
uip skills install --agent codex --local
pip install -r requirements.txt
```

## Skills used in DeltaOps

| Skill | File / artifact |
|---|---|
| `uipath-maestro-case` | `uipath/maestro/caseplan.json` |
| `uipath-api-workflow` | `uipath/api-workflows/*.json` |
| `uipath-agents` | `agents/*.py` coded agents |
| `uipath-platform` | `orchestrator/assets/*.json` |
| `uipath-human-in-the-loop` | Human review in case engine |
| `uipath-solution` | `uipath/solution/DeltaOps.uipx/` |

## Coding agent live demo (bonus points)

### Cursor / Grok Build

```bash
uip skills install --agent cursor --local
```

Open project in Cursor. Ask:

> "Using uipath-maestro-case skill, validate caseplan.json matches our 9-stage flow. Patch rules/kyc_policy.yaml for INR 1,000,000 threshold, run pytest, update codex_patch_summary.md."

### Codex

```bash
uip skills install --agent codex --local
```

Run prompt from `codex_prompts/PATCH_KYC_POLICY.md`.

### Record evidence

```bash
python -m agents.uipath_cli_agent.main --case-id DOP-2026-001
python scripts/verify_uipath_cli.py
```

Outputs:
- `outputs/DOP-2026-001/uipath_coding_agent_workflow.json`
- `outputs/uipath_cli_status.json`

## Solution deploy flow (Automation Cloud)

```bash
uip login
uip solution pack uipath/solution/DeltaOps.uipx
uip solution publish
uip solution deploy run
```

## CI/CD (non-interactive)

```bash
export UIPATH_CLI_ENABLE_ENV_AUTH=true
export UIPATH_CLI_AUTH_TOKEN=$UIPATH_TOKEN
export UIPATH_CLI_ORGANIZATION_NAME=your-org
export UIPATH_CLI_ORGANIZATION_ID=...
export UIPATH_CLI_TENANT_NAME=DefaultTenant
export UIPATH_CLI_TENANT_ID=...
uip login status
```

## Verify install

```bash
npm run verify
npm run solution:validate
python -m pytest -q
```

## If CLI unavailable

Document in `outputs/codex_patch_summary.md`:

> UiPath CLI packaging skipped — no credentials in local environment. Coding agent still performed verifiable rule patch, validation, and tests. Maestro Case orchestration runs in UiPath Automation Cloud demo.