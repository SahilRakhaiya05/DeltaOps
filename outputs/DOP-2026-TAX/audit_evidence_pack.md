# DeltaOps — Audit Evidence Pack

## 1. Case Summary

- **Domain:** tax_gst
- **Risk Level:** Medium (score 30)
- **Impacted Automations:** 1

## 2. Source Policy

```text
GST Policy Update — Effective 2026-07-01

Businesses with annual revenue above INR 2,000,000 must register for GST.
Interstate B2B supplies require IGST at 18%.

Owner: TaxOps
Domain: tax_gst
```

## 3. Policy Keywords Matched

gst, tax

## 4. Impacted Automations

- **GSTComplianceBot** (AUTO-006): Process domain tax_gst matches policy domain tax_gst.

## 5. Patch Summary

# Patch Summary — DOP-2026-TAX

**Domain:** tax_gst
**Coding agent:** Codex / Grok Build
**Date:** 2026-06-29

## Files changed

- `rules/tax_policy.yaml`
- `tests/test_tax_policy.py`

## Validation

- Rules: `rules/tax_policy.yaml`
- Tests: `tests/test_tax_policy.py`
- Command: `python -m pytest -q`

## UiPath CLI

Use `uip skills install --agent codex --local` when CLI credentials available.

## 6. Validation Result

- **Status:** Passed
- **Passed:** 3/3
- **Report:** C:\Users\Admin\Downloads\uipath\outputs\DOP-2026-TAX\test_report.json

## 7. Risk Decision

- **Route:** `auto_stage`
- **Reason:** Regulated customer-facing KYC automation changed; auto-staging permitted.

## 8. Human Approval Record

Auto-staged

## 9. Deployment Status

{
  "status": "Staged",
  "deployment_mode": "mock",
  "staged_at": "2026-06-29T04:26:50.032376+00:00",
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
    "updated_at": "2026-06-29T04:26:50.032376+00:00",
    "status": "success"
  },
  "integrations": {
    "jira": {
      "system": "jira",
      "key": "CHG-TAX",
      "summary": "Policy change update",
      "priority": "Medium",
      "status": "Ready for staging",
      "url": "https://jira.example.com/browse/CHG-TAX",
      "created_at": "2026-06-29T04:26:50.032376+00:00"
    },
    "servicenow": {
      "system": "servicenow",
      "number": "CHG002026TAX",
      "short_description": "Policy change update",
      "state": "Scheduled",
      "url": "https://servicenow.example.com/nav_to.do?uri=change_request.do?sys_id=2026TAX",
      "created_at": "2026-06-29T04:26:50.032376+00:00"
    },
    "slack": {
      "system": "slack",
      "channel": "#compliance-ops",
      "message": "Case DOP-2026-TAX staged: Policy change update",
      "delivered_at": "2026-06-29T04:26:50.032376+00:00",
      "status": "sent"
    },
    "teams": {
      "system": "teams",
      "channel": "OnboardingOps",
      "message": "DeltaOps: Policy change update ready in staging",
      "delivered_at": "2026-06-29T04:26:50.032376+00:00",
      "status": "sent"
    },
    "github_pr": {
      "system": "github",
      "repo": "deltaops",
      "branch": "codex-kyc-policy-patch",
      "pr_number": 42,
      "title": "[DOP-2026-TAX] Policy remediation patch",
      "files_changed": [
        "rules/tax_policy.yaml",
        "tests/test_tax_policy.py"
      ],
      "url": "https://github.com/example/deltaops/pull/42",
      "status": "open",
      "created_at": "2026-06-29T04:26:50.032376+00:00"
    }
  },
  "release_note": "Staged tax_gst policy v1.0.0 for case DOP-2026-TAX"
}

## 10. Final Recommendation

Proceed to staging deployment after validation passes and required approvals are recorded. Retain this evidence pack for internal audit and change-management traceability.
