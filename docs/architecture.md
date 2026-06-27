# Architecture — DeltaOps

## Problem

Enterprise automations encode policies in rules, configs, and workflows. When policies change, remediation is manual, slow, and hard to audit.

## Solution

DeltaOps converts policy changes into tested automation patches, governed by **UiPath Maestro Case** and accelerated by **coding agents**.

## System Layers

```text
┌─────────────────────────────────────────────────────────────┐
│                  UiPath Automation Cloud                     │
│  Maestro Case │ Agent Builder │ API Workflows │ Orchestrator│
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP / coded agent tasks
┌──────────────────────────▼──────────────────────────────────┐
│              DeltaOps Coded Agents (Python)               │
│  intake │ obligations │ impact │ validation │ risk │ deploy │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│           Rules / Tests / Catalogs / Evidence                  │
│  rules/kyc_policy.yaml │ tests/ │ sample_data/ │ outputs/     │
└───────────────────────────────────────────────────────────────┘
```

## Agent Types

| Agent | Type | Implementation |
|---|---|---|
| Change Intake | Agent Builder + coded fallback | `agents/intake_agent` |
| Obligation Extraction | Agent Builder + coded fallback | `agents/obligation_agent` |
| Impact Mapping | Coded agent | `agents/impact_agent` |
| Remediation Planner | Agent Builder + coded fallback | `agents/remediation_agent` |
| Coding Patch | Codex / Grok Build | `codex_prompts/` |
| Validation | Coded agent | `agents/validation_agent` |
| Risk Router | Agent Builder + coded fallback | `agents/risk_router` |
| Deployment | API Workflow + coded mock | `agents/deployment_agent` |
| Audit Evidence | Agent Builder + coded fallback | `agents/audit_agent` |

## Data Flow (KYC Demo)

1. Policy text arrives via email/API
2. Intake normalizes to `banking_kyc` case
3. Obligations extracted (threshold, country risk, documents)
4. Impact maps `CustomerOnboardingBot`, `KYC_Agent`
5. Codex patches `rules/kyc_policy.yaml` + tests
6. Validation runs 4 regression scenarios
7. Risk score 65 → human approval required
8. Mock Orchestrator assets updated
9. Audit pack generated → case closed

## External Frameworks

UiPath is the orchestration layer. External coding agents (Codex, Cursor, Grok Build) patch code. Agent Builder handles LLM reasoning tasks. No external LangChain/CrewAI required for MVP, but API Workflows can integrate them.

## Security

- Synthetic data only
- Coding agent patches limited directories
- Human approval for high-risk deployment
- Full audit trail in `outputs/audit_evidence_pack.md`