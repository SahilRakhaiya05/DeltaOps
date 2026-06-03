"""Universal obligation extractors per policy domain."""

from __future__ import annotations

import re
from typing import Any

THRESHOLD = re.compile(r"(?:above|over|exceeding)\s+(?:INR\s+)?([\d,]+)", re.I)


def _threshold(text: str, default: int = 0) -> int:
    m = THRESHOLD.search(text)
    return int(m.group(1).replace(",", "")) if m else default


def extract_kyc(text: str) -> list[dict[str, Any]]:
    t = text.lower()
    th = _threshold(text, 1_000_000)
    obs = []
    if "volume" in t or "inr" in t:
        obs.append({"id": "OBL-KYC-001", "text": f"Volume above INR {th:,} requires enhanced KYC.", "rule_type": "threshold", "severity": "High", "confidence": 0.93})
    if "high-risk country" in t or "high risk country" in t:
        obs.append({"id": "OBL-KYC-002", "text": "High-risk country requires enhanced KYC.", "rule_type": "routing", "severity": "High", "confidence": 0.91})
    if "document" in t:
        obs.append({"id": "OBL-KYC-003", "text": "Missing documents create exception.", "rule_type": "documentation", "severity": "Medium", "confidence": 0.89})
    return obs


def extract_credit(text: str) -> list[dict[str, Any]]:
    th = _threshold(text, 2_000_000)
    return [
        {"id": "OBL-CR-001", "text": f"Unsecured exposure above INR {th:,} requires manual review.", "rule_type": "threshold", "severity": "High", "confidence": 0.90},
        {"id": "OBL-CR-002", "text": "Credit score below minimum triggers decline.", "rule_type": "routing", "severity": "High", "confidence": 0.88},
    ]


def extract_procurement(text: str) -> list[dict[str, Any]]:
    th = _threshold(text, 500_000)
    return [{"id": "OBL-PR-001", "text": f"Purchases above INR {th:,} require director approval.", "rule_type": "threshold", "severity": "Medium", "confidence": 0.92}]


def extract_hr(text: str) -> list[dict[str, Any]]:
    return [{"id": "OBL-HR-001", "text": "Background verification required before access provisioning.", "rule_type": "documentation", "severity": "High", "confidence": 0.91}]


def extract_tax(text: str) -> list[dict[str, Any]]:
    th = _threshold(text, 2_000_000)
    return [
        {"id": "OBL-TX-001", "text": f"Revenue above INR {th:,} mandates GST registration.", "rule_type": "threshold", "severity": "High", "confidence": 0.94},
        {"id": "OBL-TX-002", "text": "Interstate B2B supplies require IGST.", "rule_type": "routing", "severity": "Medium", "confidence": 0.87},
    ]


def extract_insurance(text: str) -> list[dict[str, Any]]:
    th = _threshold(text, 100_000)
    return [{"id": "OBL-IN-001", "text": f"Claims above INR {th:,} require manual settlement.", "rule_type": "threshold", "severity": "Medium", "confidence": 0.90}]


def extract_healthcare(text: str) -> list[dict[str, Any]]:
    th = _threshold(text, 50_000)
    return [{"id": "OBL-HC-001", "text": f"Procedures above INR {th:,} require prior authorization.", "rule_type": "threshold", "severity": "High", "confidence": 0.92}]


def extract_security(text: str) -> list[dict[str, Any]]:
    obs = [{"id": "OBL-SEC-001", "text": "Privileged roles require MFA.", "rule_type": "access", "severity": "Critical", "confidence": 0.95}]
    if "off-hours" in text.lower() or "off hours" in text.lower():
        obs.append({"id": "OBL-SEC-002", "text": "Off-hours access requires manager approval.", "rule_type": "access", "severity": "High", "confidence": 0.90})
    return obs


EXTRACTORS = {
    "banking_kyc": extract_kyc,
    "banking_credit": extract_credit,
    "procurement": extract_procurement,
    "hr": extract_hr,
    "tax_gst": extract_tax,
    "insurance_claims": extract_insurance,
    "healthcare_prior_auth": extract_healthcare,
    "security_access": extract_security,
}


def extract_for_domain(domain: str, policy_text: str) -> list[dict[str, Any]]:
    fn = EXTRACTORS.get(domain, extract_kyc)
    return fn(policy_text)