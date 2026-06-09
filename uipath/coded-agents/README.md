# DeltaOps Coded Agents

Deployable Python coded agents aligned with [UiPath coded agents](https://docs.uipath.com/agents/automation-cloud/latest/user-guide/about-coded-agents).

## Agents

| Entry point | Wraps | Maestro stage |
|---|---|---|
| `impact_agent` | `agents.impact_agent.main` | Map Impact |
| `validation_agent` | `agents.validation_agent.main` | Validate |

## Local run

```bash
pip install -e uipath/coded-agents
deltaops-impact --policy sample_data/policy_change_examples/kyc_policy_update.txt
deltaops-validate --rules rules/kyc_policy.yaml
```

## Deploy to Orchestrator (after `uip login`)

```bash
pip install uipath
uip agent pack uipath/coded-agents
uip agent publish
```

Human-in-the-loop interrupts use Action Center — see `uipath/action-apps/compliance_review_form.json`.