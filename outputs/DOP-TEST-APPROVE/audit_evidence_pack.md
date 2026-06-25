# DeltaOps — Audit Evidence Pack

## 1. Case Summary

- **Domain:** banking_kyc
- **Risk Level:** High (score 65)
- **Impacted Automations:** 2

## 2. Source Policy

```text
Enhanced KYC Policy Update — Effective 2026-07-15

Customers with monthly transaction volume above INR 1,000,000 or high-risk country exposure must go through enhanced KYC before onboarding.

All onboarding flows must collect identity proof, address proof, and source of funds. Missing required documents must create an exception for manual review.

Low-risk customers with complete documentation may continue standard onboarding.

Owner: ComplianceOps
Domain: banking_kyc
```

## 3. Policy Keywords Matched

kyc, enhanced kyc, monthly transaction volume, high-risk country, onboarding

## 4. Impacted Automations

- **CustomerOnboardingBot** (AUTO-001): Process domain banking_kyc matches policy domain banking_kyc.
- **KYC_Agent** (AUTO-002): Process domain banking_kyc matches policy domain banking_kyc.

## 5. Patch Summary

# Patch Summary — DOP-TEST-APPROVE

**Domain:** banking_kyc
**Coding agent:** Codex / Grok Build
**Date:** 2026-06-29

## Files changed

- `rules/kyc_policy.yaml`
- `tests/test_kyc_policy.py`

## Validation

- Rules: `rules/kyc_policy.yaml`
- Tests: `tests/test_kyc_policy.py`
- Command: `python -m pytest -q`

## UiPath CLI

Use `uip skills install --agent codex --local` when CLI credentials available.

## 6. Validation Result

- **Status:** Passed
- **Passed:** 4/4
- **Report:** C:\Users\Admin\Downloads\uipath\outputs\DOP-TEST-APPROVE\test_report.json

## 7. Risk Decision

- **Route:** `human_review_required`
- **Reason:** Regulated customer-facing KYC automation changed; compliance approval required before staging.

## 8. Human Approval Record

Approved

## 9. Deployment Status

{
  "status": "Staged",
  "deployment_mode": "mock",
  "staged_at": "2026-06-29T04:26:40.045384+00:00",
  "environment": "DeltaOps.Staging",
  "orchestrator_assets": {
    "KYC_RULE_VERSION": "1.0.0",
    "KYC_MONTHLY_VOLUME_THRESHOLD_INR": 1000000,
    "DeltaOps.DeploymentMode": "mock"
  },
  "tickets": {
    "jira": {
      "key": "CHG-4821",
      "summary": "Stage KYC policy v1.0.0 \u2014 threshold INR 1,000,000",
      "status": "Ready for staging"
    },
    "servicenow": {
      "number": "CHG004821",
      "state": "Scheduled"
    }
  },
  "notifications": [
    {
      "channel": "slack",
      "message": "KYC policy v1.0.0 staged. Threshold: INR 1,000,000."
    },
    {
      "channel": "teams",
      "message": "DeltaOps: KYC remediation staged for OnboardingOps review."
    }
  ],
  "orchestrator": {
    "system": "orchestrator",
    "folder": "DeltaOps",
    "assets_updated": {
      "KYC_RULE_VERSION": "1.0.0",
      "KYC_MONTHLY_VOLUME_THRESHOLD_INR": 1000000,
      "DeltaOps.Environment": "Staging",
      "DeltaOps.DeploymentMode": "mock",
      "DeltaOps.RiskThresholds": "{\"high\": 50, \"critical\": 80}"
    },
    "updated_at": "2026-06-29T04:26:40.045384+00:00",
    "status": "success"
  },
  "integrations": {
    "jira": {
      "system": "jira",
      "key": "CHG-APPROVE",
      "summary": "Enhanced KYC threshold update",
      "priority": "High",
      "status": "Ready for staging",
      "url": "https://jira.example.com/browse/CHG-APPROVE",
      "created_at": "2026-06-29T04:26:40.045384+00:00"
    },
    "servicenow": {
      "system": "servicenow",
      "number": "CHG00TESTAPPROVE",
      "short_description": "Enhanced KYC threshold update",
      "state": "Scheduled",
      "url": "https://servicenow.example.com/nav_to.do?uri=change_request.do?sys_id=TESTAPPROVE",
      "created_at": "2026-06-29T04:26:40.045384+00:00"
    },
    "slack": {
      "system": "slack",
      "channel": "#compliance-ops",
      "message": "Case DOP-TEST-APPROVE staged: Enhanced KYC threshold update",
      "delivered_at": "2026-06-29T04:26:40.045384+00:00",
      "status": "sent"
    },
    "teams": {
      "system": "teams",
      "channel": "OnboardingOps",
      "message": "DeltaOps: Enhanced KYC threshold update ready in staging",
      "delivered_at": "2026-06-29T04:26:40.045384+00:00",
      "status": "sent"
    },
    "github_pr": {
      "system": "github",
      "repo": "deltaops",
      "branch": "codex-kyc-policy-patch",
      "pr_number": 42,
      "title": "[DOP-TEST-APPROVE] Policy remediation patch",
      "files_changed": [
        "rules/kyc_policy.yaml",
        "tests/test_kyc_policy.py"
      ],
      "url": "https://github.com/example/deltaops/pull/42",
      "status": "open",
      "created_at": "2026-06-29T04:26:40.045384+00:00"
    }
  },
  "release_note": "Staged banking_kyc policy v1.0.0 for case DOP-TEST-APPROVE"
}

## 10. Final Recommendation

Proceed to staging deployment after validation passes and required approvals are recorded. Retain this evidence pack for internal audit and change-management traceability.
