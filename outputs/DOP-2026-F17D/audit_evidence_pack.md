# DeltaOps — Audit Evidence Pack

## 1. Case Summary

- **Domain:** hr
- **Risk Level:** Low (score 10)
- **Impacted Automations:** 1

## 2. Source Policy

```text
HR Onboarding Policy Update — Effective 2026-09-01

All new hires must complete background verification before system access is provisioned.

Owner: HROps
Domain: hr
```

## 3. Policy Keywords Matched

hr, background verification, system access, new hire

## 4. Impacted Automations

- **EmployeeOnboardingBot** (AUTO-005): Process domain hr matches policy domain hr.

## 5. Patch Summary

# Patch Summary — DOP-2026-F17D

**Domain:** hr
**Coding agent:** Codex / Grok Build
**Date:** 2026-06-28

## Files changed

- `rules/hr_policy.yaml`
- `tests/test_hr_policy.py`

## Validation

- Rules: `rules/hr_policy.yaml`
- Tests: `tests/test_hr_policy.py`
- Command: `python -m pytest -q`

## UiPath CLI

Use `uip skills install --agent codex --local` when CLI credentials available.

## 6. Validation Result

- **Status:** Passed
- **Passed:** 3/3
- **Report:** C:\Users\Admin\Downloads\uipath\outputs\DOP-2026-F17D\test_report.json

## 7. Risk Decision

- **Route:** `auto_stage`
- **Reason:** Regulated customer-facing KYC automation changed; auto-staging permitted.

## 8. Human Approval Record

Auto-staged

## 9. Deployment Status

{
  "status": "Staged",
  "deployment_mode": "mock",
  "staged_at": "2026-06-28T17:47:36.425609+00:00",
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
    "updated_at": "2026-06-28T17:47:36.425609+00:00",
    "status": "success"
  },
  "integrations": {
    "jira": {
      "system": "jira",
      "key": "CHG-F17D",
      "summary": "HR onboarding policy update",
      "priority": "Low",
      "status": "Ready for staging",
      "url": "https://jira.example.com/browse/CHG-F17D",
      "created_at": "2026-06-28T17:47:36.425609+00:00"
    },
    "servicenow": {
      "system": "servicenow",
      "number": "CHG002026F17D",
      "short_description": "HR onboarding policy update",
      "state": "Scheduled",
      "url": "https://servicenow.example.com/nav_to.do?uri=change_request.do?sys_id=2026F17D",
      "created_at": "2026-06-28T17:47:36.425609+00:00"
    },
    "slack": {
      "system": "slack",
      "channel": "#compliance-ops",
      "message": "Case DOP-2026-F17D staged: HR onboarding policy update",
      "delivered_at": "2026-06-28T17:47:36.425609+00:00",
      "status": "sent"
    },
    "teams": {
      "system": "teams",
      "channel": "OnboardingOps",
      "message": "DeltaOps: HR onboarding policy update ready in staging",
      "delivered_at": "2026-06-28T17:47:36.425609+00:00",
      "status": "sent"
    },
    "github_pr": {
      "system": "github",
      "repo": "deltaops",
      "branch": "codex-kyc-policy-patch",
      "pr_number": 42,
      "title": "[DOP-2026-F17D] Policy remediation patch",
      "files_changed": [
        "rules/hr_policy.yaml",
        "tests/test_hr_policy.py"
      ],
      "url": "https://github.com/example/deltaops/pull/42",
      "status": "open",
      "created_at": "2026-06-28T17:47:36.425609+00:00"
    }
  },
  "release_note": "Staged hr policy v1.0.0 for case DOP-2026-F17D"
}

## 10. Final Recommendation

Proceed to staging deployment after validation passes and required approvals are recorded. Retain this evidence pack for internal audit and change-management traceability.
