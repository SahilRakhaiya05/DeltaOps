# UiPath Labs Import Playbook (~30 minutes)

Use this when your [Labs access](https://forms.office.com/e/uZBc5TezXA) email arrives.

## Prerequisites

- Labs tenant credentials from UiPath email
- Node.js 18+
- Python 3.11+

```bash
npm install -g @uipath/cli
uip login                    # use Labs tenant URL from email
uip login status
uip skills install --local
```

## Step 1 — Verify local bridge (5 min)

```bash
cd deltaops
npm run setup
npm run test
npm run start                # keep running — Cloud will call this OR deploy API
```

Set environment variable for API Workflows:
```
DELTAOPS_API_URL=https://your-deployed-api-or-ngrok-url
```

For local-only Labs testing with ngrok:
```bash
ngrok http 8000
# Copy HTTPS URL → DELTAOPS_API_URL
```

## Step 2 — Data Fabric entities (5 min)

In **Data Service**, create entities from schemas:

| Entity | Schema file |
|---|---|
| PolicyChangeCase | `uipath/data-fabric/entities/PolicyChangeCase.json` |
| Obligation | `uipath/data-fabric/entities/Obligation.json` |
| AffectedAutomation | `uipath/data-fabric/entities/AffectedAutomation.json` |
| PatchArtifact | `uipath/data-fabric/entities/PatchArtifact.json` |
| TestRun | `uipath/data-fabric/entities/TestRun.json` |

Checklist: `uipath/labs/import_checklist.json`

## Step 3 — Maestro Case (10 min)

1. Open **Studio Web** → New **Maestro Case** project: `DeltaOps`
2. Import stage design from `uipath/maestro/caseplan.json`
3. Configure case trigger: API / manual with fields from caseplan `fields`
4. Bind tasks:
   - **AI Agent tasks** → Agent Builder agents (use prompts in `agent_builder_prompts/`)
   - **API Workflow tasks** → `uipath/api-workflows/*.json` (set `DELTAOPS_API_URL`)
   - **Human task** → Action App from `uipath/action-apps/compliance_review_form.json`
5. Add secondary stages: `validation_rework`, `rejected_closure`, `escalated_review`
6. Add CMMN rules from `caseplan.json` → `cmmnRules`
7. **Validate → Publish → Deploy** to Labs folder

## Step 4 — Coded agents (5 min)

```bash
pip install -e uipath/coded-agents
uip agent pack uipath/coded-agents
uip agent publish
```

Create Orchestrator processes for `impact_agent` and `validation_agent`.

## Step 5 — Orchestrator assets (3 min)

Create assets per `orchestrator/assets/*.json`:

- `DeltaOps.Environment` = `Labs`
- `KYC_RULE_VERSION` = `2.1.0`
- `KYC_MONTHLY_VOLUME_THRESHOLD_INR` = `1000000`
- `DeltaOps.RiskThresholds` = JSON from repo
- `DeltaOps.DeploymentMode` = `staging`

## Step 6 — Solution pack (2 min)

```bash
npm run solution:validate
uip solution pack uipath/solution/DeltaOps.uipx
uip solution publish
uip solution deploy run
```

## Step 7 — Smoke test

1. Trigger case with `sample_data/policy_change_examples/kyc_policy_update.txt`
2. Verify stages: Intake → Impact → Validate → Govern (human if risk ≥ 50) → Deploy → Audit
3. Approve human task → case closes with audit pack

Record result in `outputs/labs_import_status.json`:

```bash
python scripts/record_labs_status.py --status success --folder "Labs/DeltaOps"
```

## Troubleshooting

| Issue | Fix |
|---|---|
| API Workflow can't reach agents | Set `DELTAOPS_API_URL`; use ngrok for local |
| Agent Builder agent missing | Create from `agent_builder_prompts/*.md` |
| Human task not appearing | Risk score must be ≥ 50 for KYC demo |
| Coded agent deploy fails | `pip install uipath` then re-pack |

## References

- [Maestro Case intro](https://docs.uipath.com/maestro/automation-cloud/latest/user-guide/introduction-to-maestro-case)
- [Agent Builder](https://docs.uipath.com/agents/automation-cloud/latest/user-guide/building-an-agent-in-studio-web)
- [Coding agents CLI](https://docs.uipath.com/uipath-cli/standalone/latest/user-guide/coding-agents)