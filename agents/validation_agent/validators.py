"""Universal policy validators — one evaluator per enterprise domain."""

from __future__ import annotations

from typing import Any, Callable

Evaluator = Callable[[dict, dict], dict]


def evaluate_kyc(entity: dict, rules: dict) -> dict:
    enhanced = rules.get("enhanced_kyc", {})
    threshold = enhanced.get("monthly_volume_threshold", 0)
    high_risk = set(enhanced.get("high_risk_countries", []))
    required = set(enhanced.get("required_documents", []))
    docs = set(entity.get("documents", []))
    reasons: list[str] = []

    if required - docs:
        return {"action": "document_exception", "exception_required": True, "reasons": ["missing_required_documents"]}
    if entity.get("monthly_volume_inr", 0) > threshold:
        return {"action": "enhanced_kyc_review", "enhanced_kyc_required": True, "reasons": ["monthly_volume_above_threshold"]}
    if entity.get("country_code", "") in high_risk:
        return {"action": "enhanced_kyc_review", "enhanced_kyc_required": True, "reasons": ["high_risk_country"]}
    return {"action": "standard_onboarding", "standard_onboarding": True, "reasons": ["low_risk_eligible"]}


def evaluate_credit(entity: dict, rules: dict) -> dict:
    risk = rules.get("credit_risk", {})
    max_exp = risk.get("max_unsecured_exposure", 0)
    min_score = risk.get("min_credit_score", 0)
    sectors = set(risk.get("high_risk_sectors", []))
    amount = entity.get("loan_amount_inr", 0)
    score = entity.get("credit_score", 0)
    sector = entity.get("business_sector", "")

    if sector in sectors:
        return {"action": "manual_credit_review", "review_required": True, "reasons": ["high_risk_sector"]}
    if score < min_score:
        return {"action": "decline_application", "declined": True, "reasons": ["credit_score_below_minimum"]}
    if amount > max_exp:
        return {"action": "manual_credit_review", "review_required": True, "reasons": ["exposure_above_limit"]}
    return {"action": "auto_approve", "approved": True, "reasons": ["within_policy_limits"]}


def evaluate_procurement(entity: dict, rules: dict) -> dict:
    approval = rules.get("approval", {})
    director_th = approval.get("director_threshold", 0)
    manager_th = approval.get("manager_threshold", 0)
    amount = entity.get("purchase_amount_inr", 0)

    if amount > director_th:
        return {"action": "director_approval", "elevated": True, "reasons": ["above_director_threshold"]}
    if amount > manager_th:
        return {"action": "manager_approval", "elevated": False, "reasons": ["above_manager_threshold"]}
    return {"action": "standard_approval", "auto_ok": True, "reasons": ["within_standard_limit"]}


def evaluate_hr(entity: dict, rules: dict) -> dict:
    onboarding = rules.get("onboarding", {})
    required = set(onboarding.get("required_documents", []))
    docs = set(entity.get("documents", []))
    bg_check = entity.get("background_check_complete", False)

    if not onboarding.get("background_check_required", True) or bg_check:
        if required - docs:
            return {"action": "hr_exception", "exception_required": True, "reasons": ["missing_hr_documents"]}
        return {"action": "provision_access", "provision_ok": True, "reasons": ["onboarding_complete"]}
    return {"action": "hold_pending_verification", "hold_required": True, "reasons": ["background_check_pending"]}


def evaluate_tax(entity: dict, rules: dict) -> dict:
    gst = rules.get("gst", {})
    threshold = gst.get("registration_threshold_inr", 0)
    rate = gst.get("default_rate_percent", 18)
    revenue = entity.get("annual_revenue_inr", 0)
    interstate = entity.get("interstate_supply", False)

    if revenue > threshold and not entity.get("gst_registered", False):
        return {"action": "mandatory_registration", "registration_required": True, "reasons": ["revenue_above_threshold"]}
    if interstate and entity.get("invoice_type") == "B2B":
        return {"action": "igst_applicable", "tax_rate": rate, "reasons": ["interstate_b2b"]}
    return {"action": "standard_gst", "tax_rate": rate, "reasons": ["standard_domestic"]}


def evaluate_insurance(entity: dict, rules: dict) -> dict:
    claims = rules.get("claims", {})
    auto_limit = claims.get("auto_settlement_limit_inr", 0)
    amount = entity.get("claim_amount_inr", 0)
    fraud_score = entity.get("fraud_score", 0)

    if fraud_score > claims.get("fraud_review_threshold", 0.7):
        return {"action": "fraud_investigation", "investigation_required": True, "reasons": ["high_fraud_score"]}
    if amount > auto_limit:
        return {"action": "manual_settlement", "manual_review": True, "reasons": ["above_auto_settlement_limit"]}
    return {"action": "auto_settle", "auto_settled": True, "reasons": ["within_auto_limit"]}


def evaluate_healthcare(entity: dict, rules: dict) -> dict:
    prior = rules.get("prior_auth", {})
    cost_th = prior.get("procedure_cost_threshold_inr", 0)
    cost = entity.get("procedure_cost_inr", 0)
    experimental = entity.get("experimental_procedure", False)

    if experimental:
        return {"action": "clinical_review", "review_required": True, "reasons": ["experimental_procedure"]}
    if cost > cost_th:
        return {"action": "prior_auth_required", "prior_auth_required": True, "reasons": ["cost_above_threshold"]}
    return {"action": "auto_approve", "auto_approved": True, "reasons": ["routine_procedure"]}


def evaluate_security(entity: dict, rules: dict) -> dict:
    access = rules.get("access_control", {})
    privileged = set(access.get("privileged_roles", []))
    role = entity.get("requested_role", "")
    mfa = entity.get("mfa_enabled", False)

    if role in privileged and not mfa:
        return {"action": "deny_access", "denied": True, "reasons": ["privileged_role_requires_mfa"]}
    if entity.get("off_hours_access", False) and not entity.get("manager_approved", False):
        return {"action": "escalate_access", "escalation_required": True, "reasons": ["off_hours_access"]}
    return {"action": "grant_access", "granted": True, "reasons": ["policy_compliant"]}


EVALUATORS: dict[str, Evaluator] = {
    "banking_kyc": evaluate_kyc,
    "banking_credit": evaluate_credit,
    "procurement": evaluate_procurement,
    "hr": evaluate_hr,
    "tax_gst": evaluate_tax,
    "insurance_claims": evaluate_insurance,
    "healthcare_prior_auth": evaluate_healthcare,
    "security_access": evaluate_security,
}

DOMAIN_SCENARIOS: dict[str, list[dict[str, Any]]] = {
    "banking_kyc": [
        {"name": "high_volume", "entity": {"monthly_volume_inr": 1_500_000, "country_code": "IN", "documents": ["identity_proof", "address_proof", "source_of_funds"]}, "check": lambda r: r.get("enhanced_kyc_required")},
        {"name": "high_risk_country", "entity": {"monthly_volume_inr": 50_000, "country_code": "IR", "documents": ["identity_proof", "address_proof", "source_of_funds"]}, "check": lambda r: r.get("enhanced_kyc_required")},
        {"name": "missing_docs", "entity": {"monthly_volume_inr": 25_000, "country_code": "IN", "documents": ["identity_proof"]}, "check": lambda r: r.get("exception_required")},
        {"name": "low_risk", "entity": {"monthly_volume_inr": 25_000, "country_code": "IN", "documents": ["identity_proof", "address_proof", "source_of_funds"]}, "check": lambda r: r.get("standard_onboarding")},
    ],
    "banking_credit": [
        {"name": "auto_approve", "entity": {"loan_amount_inr": 500_000, "credit_score": 720, "business_sector": "retail"}, "check": lambda r: r.get("approved")},
        {"name": "low_score_decline", "entity": {"loan_amount_inr": 200_000, "credit_score": 580, "business_sector": "retail"}, "check": lambda r: r.get("declined")},
        {"name": "high_exposure_review", "entity": {"loan_amount_inr": 3_000_000, "credit_score": 750, "business_sector": "retail"}, "check": lambda r: r.get("review_required")},
        {"name": "high_risk_sector", "entity": {"loan_amount_inr": 100_000, "credit_score": 700, "business_sector": "gambling"}, "check": lambda r: r.get("review_required")},
    ],
    "procurement": [
        {"name": "standard", "entity": {"purchase_amount_inr": 50_000}, "check": lambda r: r.get("auto_ok")},
        {"name": "manager", "entity": {"purchase_amount_inr": 250_000}, "check": lambda r: r.get("action") == "manager_approval"},
        {"name": "director", "entity": {"purchase_amount_inr": 750_000}, "check": lambda r: r.get("elevated")},
    ],
    "hr": [
        {"name": "complete", "entity": {"background_check_complete": True, "documents": ["identity_proof", "employment_contract", "tax_forms"]}, "check": lambda r: r.get("provision_ok")},
        {"name": "bg_pending", "entity": {"background_check_complete": False, "documents": ["identity_proof"]}, "check": lambda r: r.get("hold_required")},
        {"name": "missing_docs", "entity": {"background_check_complete": True, "documents": ["identity_proof"]}, "check": lambda r: r.get("exception_required")},
    ],
    "tax_gst": [
        {"name": "registration_required", "entity": {"annual_revenue_inr": 5_000_000, "gst_registered": False}, "check": lambda r: r.get("registration_required")},
        {"name": "interstate_b2b", "entity": {"annual_revenue_inr": 1_000_000, "gst_registered": True, "interstate_supply": True, "invoice_type": "B2B"}, "check": lambda r: r.get("action") == "igst_applicable"},
        {"name": "standard", "entity": {"annual_revenue_inr": 500_000, "gst_registered": True, "interstate_supply": False}, "check": lambda r: r.get("action") == "standard_gst"},
    ],
    "insurance_claims": [
        {"name": "auto_settle", "entity": {"claim_amount_inr": 25_000, "fraud_score": 0.1}, "check": lambda r: r.get("auto_settled")},
        {"name": "manual", "entity": {"claim_amount_inr": 500_000, "fraud_score": 0.1}, "check": lambda r: r.get("manual_review")},
        {"name": "fraud", "entity": {"claim_amount_inr": 50_000, "fraud_score": 0.9}, "check": lambda r: r.get("investigation_required")},
    ],
    "healthcare_prior_auth": [
        {"name": "auto", "entity": {"procedure_cost_inr": 15_000, "experimental_procedure": False}, "check": lambda r: r.get("auto_approved")},
        {"name": "prior_auth", "entity": {"procedure_cost_inr": 250_000, "experimental_procedure": False}, "check": lambda r: r.get("prior_auth_required")},
        {"name": "experimental", "entity": {"procedure_cost_inr": 50_000, "experimental_procedure": True}, "check": lambda r: r.get("review_required")},
    ],
    "security_access": [
        {"name": "grant", "entity": {"requested_role": "analyst", "mfa_enabled": True}, "check": lambda r: r.get("granted")},
        {"name": "deny_no_mfa", "entity": {"requested_role": "admin", "mfa_enabled": False}, "check": lambda r: r.get("denied")},
        {"name": "off_hours", "entity": {"requested_role": "analyst", "mfa_enabled": True, "off_hours_access": True, "manager_approved": False}, "check": lambda r: r.get("escalation_required")},
    ],
}


def evaluate_entity(domain: str, entity: dict, rules: dict) -> dict:
    evaluator = EVALUATORS.get(domain, evaluate_kyc)
    return evaluator(entity, rules)


def get_scenarios(domain: str) -> list[dict[str, Any]]:
    return DOMAIN_SCENARIOS.get(domain, DOMAIN_SCENARIOS["banking_kyc"])