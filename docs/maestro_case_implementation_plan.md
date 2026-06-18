# Maestro Case Implementation Plan — DeltaOps

This plan maps the local deterministic MVP to UiPath Maestro Case stages defined in the PRD.

## Case Definition

| Field | Type | Initial Value |
|---|---|---|
| `case_id` | Text | Auto-generated `DOP-YYYY-NNN` |
| `title` | Text | From intake agent |
| `domain` | Choice | `banking_kyc` |
| `source_type` | Choice | `email`, `upload`, `api`, `manual` |
| `raw_policy_text` | Long text | Policy body |
| `deadline` | Date | e.g. `2026-07-15` |
| `status` | Choice | Lifecycle status |
| `risk_score` | Number | From impact + risk router |
| `risk_level` | Choice | Low / Medium / High / Critical |
| `impacted_automations` | JSON | `outputs/impact_result.json` |
| `patch_summary` | Long text | `outputs/codex_patch_summary.md` |
| `test_result` | JSON | `outputs/test_report.json` |
| `approval_decision` | Choice | Approved / Rejected / Escalated |
| `audit_pack_url` | Text | `outputs/audit_evidence_pack.md` |

## Stage-by-Stage Implementation

### Stage 1 — Intake

**Goal:** Normalize incoming policy change into structured case data.

| Item | UiPath Component | Implementation |
|---|---|---|
| Trigger | API Workflow or Form | Accept email/upload/JSON with `raw_text` |
| Task | Agent Builder — Change Intake Agent | Extract title, domain, deadline, summary |
| Exit rule | Case rule | `status = IntakeParsed` when `case_id` and `domain` set |

**Demo input:** `sample_data/policy_change_examples/kyc_policy_update.txt`

---

### Stage 2 — Understand Change (Obligation Extraction)

**Goal:** Convert policy text to structured obligations.

| Item | UiPath Component | Implementation |
|---|---|---|
| Task | Agent Builder — Obligation Extraction Agent | Return JSON obligations array |
| Exit rule | If obligations count = 0 | Route to audit closure (informational) |
| Exit rule | If obligations count > 0 | `status = ObligationsExtracted` |

**Expected obligation:** Enhanced KYC for volume > INR 1,000,000 or high-risk country.

---

### Stage 3 — Map Impact

**Goal:** Identify impacted automations and blast radius.

| Item | UiPath Component | Implementation |
|---|---|---|
| Task | Coded agent / API call | `POST /impact` or run `python -m agents.impact_agent.main` |
| Data | Process + automation catalogs | `sample_data/*.csv` |
| Artifact | Case field `impacted_automations` | Store `outputs/impact_result.json` |
| Exit rule | Impacted count > 0 | `status = ImpactMapped` |
| Exit rule | Impacted count = 0 | Generate no-impact audit, close |

**Expected output:** `CustomerOnboardingBot`, `KYC_Agent`, risk level High.

---

### Stage 4 — Plan Remediation

**Goal:** Choose patch type, validation plan, and deployment path.

| Item | UiPath Component | Implementation |
|---|---|---|
| Task | Agent Builder — Remediation Planner | Return `rule_config_patch` plan |
| Fields | `files_to_patch` | `rules/kyc_policy.yaml`, `tests/test_kyc_policy.py` |
| Exit rule | Plan complete | `status = RemediationPlanned` |

---

### Stage 5 — Patch with Coding Agent

**Goal:** Codex patches rules, tests, and produces evidence.

| Item | UiPath Component | Implementation |
|---|---|---|
| Task | External task / human-triggered Codex session | Run `codex_prompts/PATCH_KYC_POLICY.md` prompt |
| Guardrails | Allowed directories | `rules/`, `tests/`, `agents/validation_agent/`, `outputs/` |
| Artifact | `patch_summary` | `outputs/codex_patch_summary.md` |
| Exit rule | Patch files exist | `status = PatchGenerated` |

---

### Stage 6 — Validate

**Goal:** Prove updated policy logic with regression tests.

| Item | UiPath Component | Implementation |
|---|---|---|
| Task | Coded agent / API call | `python -m agents.validation_agent.main` |
| Artifact | `test_result` | `outputs/test_report.json` |
| Exit rule | All pass | `status = ValidationPassed` |
| Exit rule | Any fail | `status = ValidationFailed` → loop to Stage 5 (max 2 retries) |

---

### Stage 7 — Govern Exception

**Goal:** Route by risk — auto-stage vs human approval.

| Item | UiPath Component | Implementation |
|---|---|---|
| Task | Agent Builder — Risk Router | Score using PRD formula |
| Rule | `risk_score < 50` | Auto-proceed to Stage 8 |
| Rule | `risk_score >= 50` | Create human task, `status = HumanReviewRequired` |
| Human task | Maestro Case action | Approve staging / Reject / Escalate |

**Demo expectation:** Score ~65 → High → one human approval task.

---

### Stage 8 — Stage / Deploy

**Goal:** Apply validated change in controlled environment.

| Item | UiPath Component | Implementation |
|---|---|---|
| Task | API Workflow | Update mock Orchestrator assets |
| Assets | `KYC_RULE_VERSION`, `KYC_MONTHLY_VOLUME_THRESHOLD_INR` | Set to patched values |
| Integrations | Mock Jira/ServiceNow/Slack | Create ticket + notification |
| Exit rule | Deployment succeeds | `status = Staged` |

---

### Stage 9 — Close with Audit

**Goal:** Generate complete evidence pack and close case.

| Item | UiPath Component | Implementation |
|---|---|---|
| Task | Agent Builder — Audit Evidence Agent | Or coded `python -m agents.audit_agent.main` |
| Artifact | `audit_pack_url` | `outputs/audit_evidence_pack.md` |
| Exit rule | Audit generated | `status = Closed` |

## Case Transition Rules (Maestro Case Rules)

```
New → IntakeParsed (raw text received)
IntakeParsed → ObligationsExtracted (obligations > 0)
ObligationsExtracted → ImpactMapped (impacted > 0)
ImpactMapped → RemediationPlanned
RemediationPlanned → PatchGenerated
PatchGenerated → ValidationRunning → ValidationPassed | ValidationFailed
ValidationFailed → RemediationPlanned (retry < 2) | Escalated (retry >= 2)
ValidationPassed → Staged (risk < 50) | HumanReviewRequired (risk >= 50)
HumanReviewRequired → Approved | Rejected
Approved → Staged
Staged → AuditGenerated → Closed
```

## API Workflow Endpoints (Optional Bridge)

| Endpoint | Calls | Returns |
|---|---|---|
| `POST /impact` | Impact agent CLI | `impact_result.json` |
| `POST /validate` | Validation agent CLI | `test_report.json` |
| `POST /audit-pack` | Audit agent CLI | `audit_evidence_pack.md` |

## Human Review Task Fields

- Policy summary
- Extracted obligations
- Impacted automations
- Files changed (from patch summary)
- Test results
- Risk score and reason
- Actions: **Approve staging**, Reject patch, Escalate

## Demo Checklist

- [ ] Case opens from KYC policy text
- [ ] Obligations visible on case
- [ ] Impact shows CustomerOnboardingBot + KYC_Agent
- [ ] Codex patch evidence attached
- [ ] ValidationPassed with 4/4 tests
- [ ] Human task created for High risk
- [ ] Mock Orchestrator asset updated
- [ ] Audit pack generated and case closed