"""Tests for audit evidence pack generator."""

import json
from pathlib import Path

from agents.audit_agent.main import generate_audit_pack
from agents.common.io_utils import read_text


def test_generate_audit_pack_contains_required_sections() -> None:
    root = Path(__file__).resolve().parents[1]
    policy_text = read_text(root / "sample_data" / "policy_change_examples" / "kyc_policy_update.txt")
    impact_result = {
        "case_domain": "banking_kyc",
        "risk_score": 65,
        "risk_level": "High",
        "policy_keywords_matched": ["kyc", "onboarding"],
        "impacted_automations": [
            {
                "automation_id": "AUTO-001",
                "name": "CustomerOnboardingBot",
                "impact_reason": "Uses KYC eligibility logic",
                "owner": "OnboardingOps",
                "risk_level": "High",
                "recommended_patch_files": ["rules/kyc_policy.yaml"],
            }
        ],
    }
    test_report = {"status": "Passed", "total": 4, "passed": 4, "failed": 0, "report_path": "outputs/test_report.json"}

    content = generate_audit_pack(
        policy_text,
        impact_result,
        test_report,
        patch_summary="Updated KYC threshold to INR 1,000,000.",
        approval_decision="Approved by Compliance Lead",
    )

    assert "# DeltaOps — Audit Evidence Pack" in content
    assert "CustomerOnboardingBot" in content
    assert "human_review_required" in content
    assert "Approved by Compliance Lead" in content
    assert "Passed" in content