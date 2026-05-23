"""Universal domain registry — any enterprise policy domain."""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)

DOMAIN_CONFIG: dict[str, dict[str, Any]] = {
    "banking_kyc": {
        "display_name": "Banking KYC",
        "icon": "🏦",
        "description": "Customer identity verification, enhanced due diligence, and onboarding compliance",
        "department": "Compliance & Risk",
        "primary_bot": "CustomerOnboardingBot",
        "compliance_label": "AML / KYC Regulation",
        "tagline": "Know Your Customer at scale",
        "theme": {"color": "#00c4a0", "accent": "#0891b2", "bg": "rgba(0, 196, 160, 0.1)", "gradient": "linear-gradient(135deg, #042f2e 0%, #0d9488 50%, #0891b2 100%)", "glow": "rgba(0, 196, 160, 0.35)"},
        "keywords": ["kyc", "enhanced kyc", "monthly transaction volume", "high-risk country", "onboarding", "know your customer"],
        "process_domains": ["banking_kyc"],
        "rule_markers": ["kyc_policy"],
        "rules_file": "rules/kyc_policy.yaml",
        "test_file": "tests/test_kyc_policy.py",
        "regulated": True,
        "customer_facing": True,
        "demo_policy": "sample_data/policy_change_examples/kyc_policy_update.txt",
    },
    "banking_credit": {
        "display_name": "Banking Credit",
        "icon": "💳",
        "description": "Loan origination, creditworthiness checks, and lending policy automation",
        "department": "Retail Banking",
        "primary_bot": "LoanDecisionBot",
        "compliance_label": "RBI Lending Guidelines",
        "tagline": "Lending decisions, automated",
        "theme": {"color": "#3b82f6", "accent": "#1d4ed8", "bg": "rgba(59, 130, 246, 0.1)", "gradient": "linear-gradient(135deg, #1e3a5f 0%, #2563eb 50%, #1d4ed8 100%)", "glow": "rgba(59, 130, 246, 0.35)"},
        "keywords": ["loan", "credit", "borrower", "lending", "creditworthiness"],
        "process_domains": ["banking_credit"],
        "rule_markers": ["credit_policy"],
        "rules_file": "rules/credit_policy.yaml",
        "test_file": "tests/test_credit_policy.py",
        "regulated": True,
        "customer_facing": True,
        "demo_policy": "sample_data/policy_change_examples/credit_policy_update.txt",
    },
    "procurement": {
        "display_name": "Procurement",
        "icon": "📦",
        "description": "Purchase approvals, vendor thresholds, and spend governance",
        "department": "Finance Operations",
        "primary_bot": "ProcurementApprovalBot",
        "compliance_label": "Spend Control Policy",
        "tagline": "Spend governance & vendor control",
        "theme": {"color": "#f59e0b", "accent": "#d97706", "bg": "rgba(245, 158, 11, 0.1)", "gradient": "linear-gradient(135deg, #451a03 0%, #d97706 50%, #f59e0b 100%)", "glow": "rgba(245, 158, 11, 0.35)"},
        "keywords": ["procurement", "purchase", "vendor", "approval threshold", "purchase request"],
        "process_domains": ["procurement"],
        "rule_markers": ["procurement_policy"],
        "rules_file": "rules/procurement_policy.yaml",
        "test_file": "tests/test_procurement_policy.py",
        "regulated": False,
        "customer_facing": False,
        "demo_policy": "sample_data/policy_change_examples/procurement_threshold_update.txt",
    },
    "hr": {
        "display_name": "HR Onboarding",
        "icon": "👥",
        "description": "New hire onboarding, background checks, and system access provisioning",
        "department": "Human Resources",
        "primary_bot": "EmployeeOnboardingBot",
        "compliance_label": "HR Policy & SOX",
        "tagline": "Hire-to-provision in hours",
        "theme": {"color": "#8b5cf6", "accent": "#6d28d9", "bg": "rgba(139, 92, 246, 0.1)", "gradient": "linear-gradient(135deg, #2e1065 0%, #7c3aed 50%, #8b5cf6 100%)", "glow": "rgba(139, 92, 246, 0.35)"},
        "keywords": ["hr", "employee", "background verification", "system access", "new hire"],
        "process_domains": ["hr"],
        "rule_markers": ["hr_policy"],
        "rules_file": "rules/hr_policy.yaml",
        "test_file": "tests/test_hr_policy.py",
        "regulated": False,
        "customer_facing": False,
        "demo_policy": "sample_data/policy_change_examples/hr_onboarding_policy_update.txt",
    },
    "tax_gst": {
        "display_name": "Tax / GST",
        "icon": "🧾",
        "description": "Invoice validation, GST compliance, and tax withholding rules",
        "department": "Tax & Finance",
        "primary_bot": "GSTComplianceBot",
        "compliance_label": "GST / VAT Compliance",
        "tagline": "Invoice & withholding compliance",
        "theme": {"color": "#10b981", "accent": "#059669", "bg": "rgba(16, 185, 129, 0.1)", "gradient": "linear-gradient(135deg, #064e3b 0%, #059669 50%, #10b981 100%)", "glow": "rgba(16, 185, 129, 0.35)"},
        "keywords": ["gst", "tax", "invoice", "vat", "withholding"],
        "process_domains": ["tax_gst"],
        "rule_markers": ["tax_policy"],
        "rules_file": "rules/tax_policy.yaml",
        "test_file": "tests/test_tax_policy.py",
        "regulated": True,
        "customer_facing": False,
        "demo_policy": "sample_data/policy_change_examples/tax_gst_policy_update.txt",
    },
    "insurance_claims": {
        "display_name": "Insurance Claims",
        "icon": "🛡️",
        "description": "Claim settlement, coverage validation, and deductible automation",
        "department": "Claims Operations",
        "primary_bot": "ClaimsSettlementBot",
        "compliance_label": "IRDAI Claims Guidelines",
        "tagline": "Claims settled with proof",
        "theme": {"color": "#6366f1", "accent": "#4338ca", "bg": "rgba(99, 102, 241, 0.1)", "gradient": "linear-gradient(135deg, #1e1b4b 0%, #4338ca 50%, #6366f1 100%)", "glow": "rgba(99, 102, 241, 0.35)"},
        "keywords": ["insurance", "claim", "settlement", "coverage", "deductible"],
        "process_domains": ["insurance_claims"],
        "rule_markers": ["insurance_policy"],
        "rules_file": "rules/insurance_policy.yaml",
        "test_file": "tests/test_insurance_policy.py",
        "regulated": True,
        "customer_facing": True,
        "demo_policy": "sample_data/policy_change_examples/insurance_claim_policy_update.txt",
    },
    "healthcare_prior_auth": {
        "display_name": "Healthcare Prior Auth",
        "icon": "🏥",
        "description": "Prior authorization routing, clinical criteria, and patient eligibility",
        "department": "Clinical Operations",
        "primary_bot": "PriorAuthAgent",
        "compliance_label": "HIPAA / Clinical Policy",
        "tagline": "Clinical criteria, automated routing",
        "theme": {"color": "#ec4899", "accent": "#be185d", "bg": "rgba(236, 72, 153, 0.1)", "gradient": "linear-gradient(135deg, #500724 0%, #be185d 50%, #ec4899 100%)", "glow": "rgba(236, 72, 153, 0.35)"},
        "keywords": ["prior authorization", "healthcare", "medical", "patient", "clinical"],
        "process_domains": ["healthcare_prior_auth"],
        "rule_markers": ["healthcare_policy"],
        "rules_file": "rules/healthcare_policy.yaml",
        "test_file": "tests/test_healthcare_policy.py",
        "regulated": True,
        "customer_facing": True,
        "demo_policy": "sample_data/policy_change_examples/healthcare_prior_auth_update.txt",
    },
    "security_access": {
        "display_name": "Security Access Control",
        "icon": "🔐",
        "description": "Privileged access, MFA enforcement, and role-based provisioning",
        "department": "Information Security",
        "primary_bot": "AccessProvisioningBot",
        "compliance_label": "SOC2 / ISO 27001",
        "tagline": "Zero-trust access provisioning",
        "theme": {"color": "#ef4444", "accent": "#b91c1c", "bg": "rgba(239, 68, 68, 0.1)", "gradient": "linear-gradient(135deg, #450a0a 0%, #b91c1c 50%, #ef4444 100%)", "glow": "rgba(239, 68, 68, 0.35)"},
        "keywords": ["access control", "security", "privileged", "mfa", "role-based"],
        "process_domains": ["security_access"],
        "rule_markers": ["security_policy"],
        "rules_file": "rules/security_policy.yaml",
        "test_file": "tests/test_security_policy.py",
        "regulated": True,
        "customer_facing": False,
        "demo_policy": "sample_data/policy_change_examples/security_access_policy_update.txt",
    },
}


def detect_domain(policy_text: str) -> str:
    text_lower = policy_text.lower()
    for line in policy_text.splitlines():
        if line.lower().startswith("domain:"):
            domain = line.split(":", 1)[1].strip()
            if domain in DOMAIN_CONFIG:
                return domain
    best, best_score = "unknown", 0
    for domain, cfg in DOMAIN_CONFIG.items():
        score = sum(1 for kw in cfg["keywords"] if kw in text_lower)
        if score > best_score:
            best_score, best = score, domain
    return best if best_score > 0 else "unknown"


def get_domain_config(domain: str) -> dict[str, Any]:
    if domain in DOMAIN_CONFIG:
        return DOMAIN_CONFIG[domain]
    known = ", ".join(DOMAIN_CONFIG)
    raise ValueError(
        f"Unknown policy domain {domain!r}. Select a domain on Submit change or add "
        f"'Domain: <id>' to the policy text. Supported: {known}"
    )


def list_domains() -> list[dict[str, Any]]:
    return [
        {
            "id": domain_id,
            "display_name": cfg["display_name"],
            "icon": cfg["icon"],
            "description": cfg.get("description", ""),
            "department": cfg.get("department", ""),
            "primary_bot": cfg.get("primary_bot", ""),
            "compliance_label": cfg.get("compliance_label", ""),
            "tagline": cfg.get("tagline", ""),
            "theme": cfg.get("theme", {}),
            "regulated": cfg["regulated"],
            "customer_facing": cfg["customer_facing"],
            "rules_file": cfg["rules_file"],
            "demo_policy": cfg["demo_policy"],
        }
        for domain_id, cfg in DOMAIN_CONFIG.items()
    ]