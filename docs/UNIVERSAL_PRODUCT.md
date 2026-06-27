# DeltaOps Universal — 8 Enterprise Domains

DeltaOps is **not** a single KYC demo. It is a universal policy-change-to-automation remediation platform.

## Supported domains

| Domain | Demo Bot | Policy Example |
|---|---|---|
| 🏦 Banking KYC | CustomerOnboardingBot, KYC_Agent | `kyc_policy_update.txt` |
| 💳 Banking Credit | LoanDecisionBot | `credit_policy_update.txt` |
| 📦 Procurement | ProcurementApprovalBot | `procurement_threshold_update.txt` |
| 👥 HR Onboarding | EmployeeOnboardingBot | `hr_onboarding_policy_update.txt` |
| 🧾 Tax / GST | GSTComplianceBot | `tax_gst_policy_update.txt` |
| 🛡️ Insurance Claims | ClaimsSettlementBot | `insurance_claim_policy_update.txt` |
| 🏥 Healthcare Prior Auth | PriorAuthAgent | `healthcare_prior_auth_update.txt` |
| 🔐 Security Access | AccessProvisioningBot | `security_access_policy_update.txt` |

## Run any domain

```bash
python -m agents.case_runner.main --policy sample_data/policy_change_examples/tax_gst_policy_update.txt --case-id DOP-TAX-001
```

## Run ALL domains

```bash
python -m agents.universal_runner.main
# or via API:
curl -X POST http://localhost:8000/api/universal/run-all
# or dashboard: Domains → Run All 8 Demos
```

## Architecture

Each domain has:
- Obligation extractor (`agents/obligation_agent/extractors.py`)
- Policy validator (`agents/validation_agent/validators.py`)
- Rule file (`rules/*.yaml`)
- Regression scenarios (built into validators)
- Demo policy text
- Automation in catalog

## Extend to new domains

1. Add entry to `core/domain_registry.py`
2. Add extractor in `extractors.py`
3. Add evaluator + scenarios in `validators.py`
4. Add `rules/<domain>_policy.yaml`
5. Add policy example + automation catalog row
6. Add test in `tests/test_universal_domains.py`