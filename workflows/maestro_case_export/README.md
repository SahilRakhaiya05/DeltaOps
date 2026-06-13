# Maestro Case Configuration — DeltaOps

Import this configuration into **UiPath Automation Cloud → Maestro → Cases**.

## Case Plan: DeltaOps KYC Remediation

### Case Fields

| Field | Type | Required |
|---|---|---|
| case_id | Text | Yes |
| title | Text | Yes |
| domain | Choice (`banking_kyc`, `procurement`, `hr`) | Yes |
| source_type | Choice (`email`, `upload`, `api`, `manual`) | Yes |
| raw_policy_text | Long text | Yes |
| deadline | Date | No |
| status | Choice (see lifecycle) | Yes |
| risk_score | Number | No |
| risk_level | Choice (`Low`, `Medium`, `High`, `Critical`) | No |
| impacted_automations | JSON | No |
| patch_summary | Long text | No |
| test_result | JSON | No |
| approval_decision | Choice (`Approved`, `Rejected`, `Escalated`) | No |
| audit_pack_url | Text | No |

### Stage 1 — Intake

- **Agent Builder task:** Change Intake Agent
- **Prompt:** `agent_builder_prompts/change_intake_agent.md`
- **Exit:** `status = IntakeParsed`

### Stage 2 — Understand Change

- **Agent Builder task:** Obligation Extraction Agent
- **Prompt:** `agent_builder_prompts/obligation_extraction_agent.md`
- **Rule:** If obligations = 0 → close informational

### Stage 3 — Map Impact

- **Coded agent task:** HTTP POST `http://<host>:8000/impact`
- **Or:** Run `python -m agents.impact_agent.main`
- **Exit:** `status = ImpactMapped`

### Stage 4 — Plan Remediation

- **Agent Builder task:** Remediation Planner
- **Prompt:** `agent_builder_prompts/remediation_planner_agent.md`

### Stage 5 — Patch with Coding Agent

- **External task:** Codex session using `codex_prompts/PATCH_KYC_POLICY.md`
- **Artifact:** `outputs/codex_patch_summary.md`

### Stage 6 — Validate

- **Coded agent:** HTTP POST `http://<host>:8000/validate`
- **Rule:** Fail → loop to Stage 5 (max 2 retries)

### Stage 7 — Govern Exception

- **Agent Builder:** Risk Router (`agent_builder_prompts/risk_router_agent.md`)
- **Rule:** `risk_score >= 50` → Human task
- **Human task fields:** policy summary, obligations, impacted bots, test results, risk reason
- **Actions:** Approve staging | Reject | Escalate

### Stage 8 — Stage / Deploy

- **API Workflow:** POST `/deployment` or run `python -m agents.deployment_agent.main`
- **Updates:** Orchestrator assets `KYC_RULE_VERSION`, `KYC_MONTHLY_VOLUME_THRESHOLD_INR`

### Stage 9 — Close with Audit

- **Agent Builder / coded:** Generate `outputs/audit_evidence_pack.md`
- **Exit:** `status = Closed`

## Transition Rules

```
ValidationPassed + risk < 50  → Staged (auto)
ValidationPassed + risk >= 50 → HumanReviewRequired
HumanReviewRequired + Approved → Staged
Staged → AuditGenerated → Closed
ValidationFailed + retry < 2  → RemediationPlanned
ValidationFailed + retry >= 2 → Escalated
```

## Demo Case ID

`DOP-2026-001` — Enhanced KYC threshold update