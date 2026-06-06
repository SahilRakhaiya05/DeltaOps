"""End-to-end case flow tests."""

from pathlib import Path

from agents.deployment_agent.main import stage_deployment
from agents.intake_agent.main import parse_intake
from agents.obligation_agent.main import extract_obligations
from agents.remediation_agent.main import plan_remediation
from agents.risk_router.main import route_risk
from core.case_engine import CaseEngine
from core.case_store import CaseStore

ROOT = Path(__file__).resolve().parents[1]


def test_intake_parses_kyc_policy() -> None:
    policy = (ROOT / "sample_data/policy_change_examples/kyc_policy_update.txt").read_text(encoding="utf-8")
    result = parse_intake({"source_type": "email", "raw_text": policy})
    assert result["domain"] == "banking_kyc"
    assert result["status"] == "IntakeParsed"


def test_obligation_extraction() -> None:
    policy = (ROOT / "sample_data/policy_change_examples/kyc_policy_update.txt").read_text(encoding="utf-8")
    result = extract_obligations(policy)
    assert len(result["obligations"]) >= 3


def test_remediation_plan_includes_patch_files() -> None:
    from agents.common.io_utils import read_csv
    from agents.impact_agent.main import map_impact

    policy = (ROOT / "sample_data/policy_change_examples/kyc_policy_update.txt").read_text(encoding="utf-8")
    impact = map_impact(
        policy,
        read_csv(ROOT / "sample_data/process_inventory.csv"),
        read_csv(ROOT / "sample_data/automation_catalog.csv"),
    ).to_dict()
    plan = plan_remediation(impact)
    assert "rules/kyc_policy.yaml" in plan["files_to_patch"]


def test_risk_route_high_requires_human_review() -> None:
    impact = {"risk_score": 65, "risk_level": "High", "case_domain": "banking_kyc"}
    route = route_risk(impact, {"status": "Passed", "failed": 0})
    assert route["route"] == "human_review_required"


def test_deployment_blocked_without_approval() -> None:
    risk = {"route": "human_review_required"}
    result = stage_deployment(str(ROOT / "rules/kyc_policy.yaml"), risk, approval_decision=None)
    assert result["status"] == "PendingApproval"


def test_full_case_via_engine(tmp_path: Path) -> None:
    policy = (ROOT / "sample_data/policy_change_examples/kyc_policy_update.txt").read_text(encoding="utf-8")
    engine = CaseEngine(CaseStore(tmp_path / "data"), ROOT)
    case = engine.create_case(policy, case_id="DOP-FLOW-001")
    if case["status"] == "HumanReviewRequired":
        case = engine.approve_case("DOP-FLOW-001", "Approved")
    assert case["status"] == "Closed"
    assert case["impact"]["risk_level"] == "High"