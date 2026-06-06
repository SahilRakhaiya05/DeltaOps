"""Regression tests for impact mapping agent."""

from pathlib import Path

import pytest

from agents.common.io_utils import read_csv, read_text
from agents.impact_agent.main import (
    detect_domain,
    extract_matched_keywords,
    map_impact,
)

ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "sample_data" / "policy_change_examples" / "kyc_policy_update.txt"
PROCESSES_PATH = ROOT / "sample_data" / "process_inventory.csv"
AUTOMATIONS_PATH = ROOT / "sample_data" / "automation_catalog.csv"


@pytest.fixture
def policy_text() -> str:
    return read_text(POLICY_PATH)


@pytest.fixture
def processes() -> list[dict[str, str]]:
    return read_csv(PROCESSES_PATH)


@pytest.fixture
def automations() -> list[dict[str, str]]:
    return read_csv(AUTOMATIONS_PATH)


def test_extract_kyc_keywords(policy_text: str) -> None:
    matched = extract_matched_keywords(policy_text, "banking_kyc")
    assert "kyc" in matched
    assert "enhanced kyc" in matched
    assert "onboarding" in matched


def test_detect_banking_kyc_domain(policy_text: str) -> None:
    assert detect_domain(policy_text) == "banking_kyc"


def test_map_impact_finds_expected_automations(
    policy_text: str,
    processes: list[dict[str, str]],
    automations: list[dict[str, str]],
) -> None:
    result = map_impact(policy_text, processes, automations)
    names = {a.name for a in result.impacted_automations}

    assert "CustomerOnboardingBot" in names
    assert "KYC_Agent" in names
    assert len(result.impacted_automations) == 2
    assert result.case_domain == "banking_kyc"
    assert result.risk_level == "High"
    assert result.risk_score >= 50


def test_map_impact_excludes_unrelated_automations(
    policy_text: str,
    processes: list[dict[str, str]],
    automations: list[dict[str, str]],
) -> None:
    result = map_impact(policy_text, processes, automations)
    names = {a.name for a in result.impacted_automations}

    assert "LoanDecisionBot" not in names
    assert "ProcurementApprovalBot" not in names


def test_impacted_automation_includes_patch_files(
    policy_text: str,
    processes: list[dict[str, str]],
    automations: list[dict[str, str]],
) -> None:
    result = map_impact(policy_text, processes, automations)
    onboarding = next(a for a in result.impacted_automations if a.name == "CustomerOnboardingBot")

    assert "rules/kyc_policy.yaml" in onboarding.recommended_patch_files
    assert "tests/test_kyc_policy.py" in onboarding.recommended_patch_files