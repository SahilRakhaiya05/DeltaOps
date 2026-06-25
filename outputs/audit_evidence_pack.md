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

- **CustomerOnboardingBot** (AUTO-001): Process domain is banking_kyc and owns KYC onboarding controls.
- **KYC_Agent** (AUTO-002): Process domain is banking_kyc and owns KYC onboarding controls.

## 5. Patch Summary

# Codex Patch Summary — KYC Policy Update

**Case domain:** banking_kyc  
**Coding agent:** Grok Build (MVP scaffold) / Codex (live demo)  
**Date:** 2026-06-28

## Files changed

| File | Change |
|---|---|
| `rules/kyc_policy.yaml` | KYC threshold INR 1,000,000, high-risk countries, required documents |
| `agents/validation_agent/main.py` | `evaluate_customer()` routing logic |
| `agents/impact_agent/main.py` | Deterministic impact mapping from policy keywords |
| `agents/audit_agent/main.py` | Audit evidence pack generator |
| `tests/test_kyc_policy.py` | Four regression scenarios |
| `tests/test_impact_mapping.py` | Impact mapping assertions |

## Tests run

```bash
python -m pytest -q
```

**Result:** 11 passed (4 KYC scenarios + impact mapping + audit tests)

## Validation scenarios

| Scenario | Result |
|---|---|
| Monthly volume > INR 1,000,000 | enhanced_kyc_required = true |
| Country risk = high (IR) | enhanced_kyc_required = true |
| Missing required documents | exception_required = true |
| Low-risk customer | standard_onboarding = true |

## UiPath CLI

Skipped — no CLI credentials in local build. Maestro Case orchestration planned in `docs/maestro_case_implementation_plan.md`.

## 6. Validation Result

- **Status:** Passed
- **Passed:** 4/4
- **Report:** outputs\test_report.json

## 7. Risk Decision

- **Route:** `human_review_required`
- **Reason:** Regulated customer-facing KYC automation changed; compliance approval required before staging.

## 8. Human Approval Record

Approved

## 9. Deployment Status

{
  "status": "Staged",
  "deployment_mode": "mock",
  "staged_at": "2026-06-28T11:16:37.647050+00:00",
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
  ]
}

## 10. Final Recommendation

Proceed to staging deployment after validation passes and required approvals are recorded. Retain this evidence pack for internal audit and change-management traceability.
