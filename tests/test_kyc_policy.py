"""Regression tests for KYC policy validation."""

from pathlib import Path

import pytest
import yaml

from agents.validation_agent.main import evaluate_customer, run_validation


@pytest.fixture
def rules() -> dict:
    rules_path = Path(__file__).resolve().parents[1] / "rules" / "kyc_policy.yaml"
    with rules_path.open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def test_high_volume_requires_enhanced_kyc(rules: dict) -> None:
    result = evaluate_customer(
        {
            "monthly_volume_inr": 1_500_000,
            "country_code": "IN",
            "documents": ["identity_proof", "address_proof", "source_of_funds"],
        },
        rules,
    )
    assert result["enhanced_kyc_required"] is True
    assert result["exception_required"] is False
    assert result["standard_onboarding"] is False
    assert "monthly_volume_above_threshold" in result["reasons"]


def test_high_country_risk_requires_enhanced_kyc(rules: dict) -> None:
    result = evaluate_customer(
        {
            "monthly_volume_inr": 50_000,
            "country_code": "IR",
            "documents": ["identity_proof", "address_proof", "source_of_funds"],
        },
        rules,
    )
    assert result["enhanced_kyc_required"] is True
    assert result["exception_required"] is False
    assert result["standard_onboarding"] is False
    assert "high_risk_country" in result["reasons"]


def test_missing_documents_creates_exception(rules: dict) -> None:
    result = evaluate_customer(
        {
            "monthly_volume_inr": 25_000,
            "country_code": "IN",
            "documents": ["identity_proof"],
        },
        rules,
    )
    assert result["exception_required"] is True
    assert result["enhanced_kyc_required"] is False
    assert result["standard_onboarding"] is False
    assert "missing_required_documents" in result["reasons"]


def test_low_risk_customer_standard_onboarding(rules: dict) -> None:
    result = evaluate_customer(
        {
            "monthly_volume_inr": 25_000,
            "country_code": "IN",
            "documents": ["identity_proof", "address_proof", "source_of_funds"],
        },
        rules,
    )
    assert result["standard_onboarding"] is True
    assert result["enhanced_kyc_required"] is False
    assert result["exception_required"] is False
    assert "low_risk_eligible" in result["reasons"]


def test_run_validation_all_pass(rules: dict) -> None:
    report = run_validation(rules)
    assert report.status == "Passed"
    assert report.total == 4
    assert report.passed == 4
    assert report.failed == 0