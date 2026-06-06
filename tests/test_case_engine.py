"""Tests for full case engine."""

from pathlib import Path

import pytest

from core.case_engine import CaseEngine
from core.case_store import CaseStore

ROOT = Path(__file__).resolve().parents[1]
POLICY = (ROOT / "sample_data/policy_change_examples/kyc_policy_update.txt").read_text(encoding="utf-8")


@pytest.fixture
def engine(tmp_path: Path) -> CaseEngine:
    return CaseEngine(CaseStore(tmp_path / "data"), ROOT)


def test_create_case_reaches_human_review(engine: CaseEngine) -> None:
    case = engine.create_case(POLICY, case_id="DOP-TEST-REVIEW")
    assert case["status"] == "HumanReviewRequired"
    assert case["risk_level"] == "High"
    assert len(case.get("history", [])) >= 5


def test_approve_case_closes(engine: CaseEngine) -> None:
    engine.create_case(POLICY, case_id="DOP-TEST-APPROVE")
    approved = engine.approve_case("DOP-TEST-APPROVE", "Approved")
    assert approved["status"] == "Closed"
    assert approved["deployment"]["status"] == "Staged"
    assert "integrations" in approved["deployment"]


def test_reject_case(engine: CaseEngine) -> None:
    engine.create_case(POLICY, case_id="DOP-TEST-REJECT")
    rejected = engine.approve_case("DOP-TEST-REJECT", "Rejected")
    assert rejected["status"] == "Rejected"


def test_case_history_tracked(engine: CaseEngine) -> None:
    case = engine.create_case(POLICY, case_id="DOP-TEST-HIST")
    stages = [h["stage"] for h in case["history"]]
    assert "Intake" in stages
    assert "Impact" in stages
    assert "Validation" in stages


def test_dashboard_stats(engine: CaseEngine) -> None:
    engine.create_case(POLICY, case_id="DOP-TEST-STATS")
    stats = engine.store.dashboard_stats()
    assert stats["total_cases"] >= 1