# DeltaOps — Audit Evidence Pack

## 1. Case Summary

- **Domain:** procurement
- **Risk Level:** Low (score 10)
- **Impacted Automations:** 1

## 2. Source Policy

```text
Procurement Approval Threshold Update — Effective 2026-08-01

Purchase requests above INR 500,000 require director-level approval before vendor selection.

Owner: ProcurementOps
Domain: procurement
```

## 3. Policy Keywords Matched

procurement, purchase, vendor, approval threshold, purchase request

## 4. Impacted Automations

- **ProcurementApprovalBot** (AUTO-004): Process domain procurement matches policy domain procurement.

## 5. Patch Summary

# Patch Summary — DOP-2026-CE53

**Domain:** procurement
**Coding agent:** Codex / Grok Build
**Date:** 2026-06-28

## Files changed

- `rules/procurement_policy.yaml`
- `tests/test_procurement_policy.py`

## Validation

- Rules: `rules/procurement_policy.yaml`
- Tests: `tests/test_procurement_policy.py`
- Command: `python -m pytest -q`

## UiPath CLI

Use `uip skills install --agent codex --local` when CLI credentials available.

## 6. Validation Result

- **Status:** Passed
- **Passed:** 3/3
- **Report:** C:\Users\Admin\Downloads\uipath\outputs\DOP-2026-CE53\test_report.json

## 7. Risk Decision

- **Route:** `auto_stage`
- **Reason:** Regulated customer-facing KYC automation changed; auto-staging permitted.

## 8. Human Approval Record

Auto-staged

## 9. Deployment Status

{
  "status": "Staged",
  "deployment_mode": "mock",
  "staged_at": "2026-06-28T17:58:15.799073+00:00",
  "environment": "DeltaOps.Staging",
  "orchestrator_assets": {
    "KYC_RULE_VERSION": "1.0.0",
    "KYC_MONTHLY_VOLUME_THRESHOLD_INR": 0,
    "DeltaOps.DeploymentMode": "mock"
  },
  "tickets": {
    "jira": {
      "key": "CHG-4821",
      "summary": "Stage KYC policy v1.0.0 \u2014 threshold INR 0",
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
      "message": "KYC policy v1.0.0 staged. Threshold: INR 0."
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
      "KYC_MONTHLY_VOLUME_THRESHOLD_INR": 0,
      "DeltaOps.Environment": "Staging",
      "DeltaOps.DeploymentMode": "mock",
      "DeltaOps.RiskThresholds": "{\"high\": 50, \"critical\": 80}"
    },
    "updated_at": "2026-06-28T17:58:15.799073+00:00",
    "status": "success"
  },
  "integrations": {
    "jira": {
      "system": "jira",
      "key": "CHG-CE53",
      "summary": "Procurement approval threshold update",
      "priority": "Low",
      "status": "Ready for staging",
      "url": "https://jira.example.com/browse/CHG-CE53",
      "created_at": "2026-06-28T17:58:15.799073+00:00"
    },
    "servicenow": {
      "system": "servicenow",
      "number": "CHG002026CE53",
      "short_description": "Procurement approval threshold update",
      "state": "Scheduled",
      "url": "https://servicenow.example.com/nav_to.do?uri=change_request.do?sys_id=2026CE53",
      "created_at": "2026-06-28T17:58:15.799073+00:00"
    },
    "slack": {
      "system": "slack",
      "channel": "#compliance-ops",
      "message": "Case DOP-2026-CE53 staged: Procurement approval threshold update",
      "delivered_at": "2026-06-28T17:58:15.799073+00:00",
      "status": "sent"
    },
    "teams": {
      "system": "teams",
      "channel": "OnboardingOps",
      "message": "DeltaOps: Procurement approval threshold update ready in staging",
      "delivered_at": "2026-06-28T17:58:15.799073+00:00",
      "status": "sent"
    },
    "github_pr": {
      "system": "github",
      "repo": "deltaops",
      "branch": "codex-kyc-policy-patch",
      "pr_number": 42,
      "title": "[DOP-2026-CE53] Policy remediation patch",
      "files_changed": [
        "rules/procurement_policy.yaml",
        "tests/test_procurement_policy.py"
      ],
      "url": "https://github.com/example/deltaops/pull/42",
      "status": "open",
      "created_at": "2026-06-28T17:58:15.799073+00:00"
    }
  },
  "release_note": "Staged procurement policy v1.0.0 for case DOP-2026-CE53"
}

## 10. Final Recommendation

Proceed to staging deployment after validation passes and required approvals are recorded. Retain this evidence pack for internal audit and change-management traceability.
