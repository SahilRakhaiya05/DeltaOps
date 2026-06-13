# API Workflows — DeltaOps

Connect Maestro Case stages to local/hosted coded agents via API Workflows.

## Prerequisites

1. Host the FastAPI bridge: `uvicorn api.main:app --host 0.0.0.0 --port 8000`
2. Or deploy to a cloud endpoint accessible from UiPath Automation Cloud
3. Configure API connection in Studio Web

## Endpoints

| Workflow | Method | Path | Purpose |
|---|---|---|---|
| Health check | GET | `/health` | Verify service is running |
| Intake | POST | `/intake` | Normalize policy source |
| Obligations | POST | `/obligations` | Extract structured obligations |
| Impact map | POST | `/impact` | Map impacted automations |
| Validate | POST | `/validate` | Run KYC regression scenarios |
| Risk route | POST | `/risk-route` | Determine human review vs auto-stage |
| Audit pack | POST | `/audit-pack` | Generate evidence markdown |
| Full case | POST | `/run-case` | Run all 9 stages locally |

## Example: Impact Mapping Workflow

**Trigger:** Maestro Case stage transition → `ObligationsExtracted`

**HTTP Request:**
```json
POST /impact
{
  "raw_text": "{{case.raw_policy_text}}",
  "processes_path": "sample_data/process_inventory.csv",
  "automations_path": "sample_data/automation_catalog.csv"
}
```

**Store response** in case field `impacted_automations`.

## Example: Validation Workflow

```json
POST /validate
{
  "rules_path": "rules/kyc_policy.yaml"
}
```

**Store response** in case field `test_result`. Branch on `status`:
- `Passed` → Stage 7
- `Failed` → Stage 5 (retry)

## Mock Integrations (Stage 8)

API Workflows can also call mock endpoints or write directly to Orchestrator assets:

| Integration | Mock behavior |
|---|---|
| Jira | Create `CHG-4821` change ticket |
| ServiceNow | Create `CHG004821` record |
| Slack/Teams | Notify OnboardingOps |
| Orchestrator | Update `KYC_RULE_VERSION`, `KYC_MONTHLY_VOLUME_THRESHOLD_INR` |

See `outputs/deployment_status.json` for expected mock response shape.

## UiPath Labs Setup

1. Request access: https://forms.office.com/e/uZBc5TezXA
2. In Automation Cloud, create API connection to your hosted endpoint
3. Bind Maestro Case stage tasks to API Workflow triggers
4. Use Agent Builder for intake, obligations, risk routing, audit
5. Use Codex with `uip skills install --agent codex --local` for live patching