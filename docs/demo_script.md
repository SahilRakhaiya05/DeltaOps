# Five-Minute Demo Script — DeltaOps

**Track:** UiPath Maestro Case (Track 1)  
**Deadline:** June 29, 2026

## 0:00–0:30 — Problem

"Enterprise policies change constantly, but automations don't update themselves. Teams manually interpret changes, patch bots, test, approve, and collect audit evidence."

## 0:30–1:05 — Trigger policy case

- Show `sample_data/policy_change_examples/kyc_policy_update.txt`
- Open Maestro Case → new case `DOP-2026-001`
- Status: `New` → `IntakeParsed`
- **Or locally:** `python -m agents.case_runner.main`

## 1:05–1:45 — Agents understand and map impact

- Show obligations: threshold INR 1M, high-risk country, missing docs
- Show impacted automations: `CustomerOnboardingBot`, `KYC_Agent`
- Risk: High (65)

## 1:45–2:50 — Codex live patch (BONUS POINTS)

- Show Codex prompt from `codex_prompts/PATCH_KYC_POLICY.md`
- Codex edits `rules/kyc_policy.yaml`, tests, runs `python -m pytest -q`
- Writes `outputs/codex_patch_summary.md`

## 2:50–3:30 — Validation

- Show `outputs/test_report.json` — 4/4 passed
- Maestro Case status: `ValidationPassed`

## 3:30–4:15 — Risk routing and approval

- Risk route: `human_review_required`
- Show human task: Approve staging
- Reviewer approves

## 4:15–4:45 — Deployment/staging

- Show `outputs/deployment_status.json`
- Orchestrator assets updated
- Jira/Slack mock notifications

## 4:45–5:00 — Audit closure

- Show `outputs/audit_evidence_pack.md`
- Close case: "From policy change to tested automation patch with governed audit trail."

## Video requirements (Devpost)

- Max 5 minutes
- Show solution **running** (Maestro Case + agents)
- Walk through architecture
- Show where humans fit in
- Show coding agent usage for bonus points