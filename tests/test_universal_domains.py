"""Universal multi-domain policy tests."""

from pathlib import Path

import pytest
import yaml

from agents.obligation_agent.main import extract_obligations
from agents.validation_agent.main import run_validation_for_domain
from agents.validation_agent.validators import evaluate_entity
from core.domain_registry import DOMAIN_CONFIG, detect_domain, list_domains

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("domain_id", list(DOMAIN_CONFIG.keys()))
def test_domain_detected_from_policy(domain_id: str) -> None:
    cfg = DOMAIN_CONFIG[domain_id]
    policy_path = ROOT / cfg["demo_policy"]
    if not policy_path.exists():
        pytest.skip(f"No demo policy for {domain_id}")
    text = policy_path.read_text(encoding="utf-8")
    assert detect_domain(text) == domain_id


@pytest.mark.parametrize("domain_id", list(DOMAIN_CONFIG.keys()))
def test_obligations_extracted(domain_id: str) -> None:
    cfg = DOMAIN_CONFIG[domain_id]
    policy_path = ROOT / cfg["demo_policy"]
    if not policy_path.exists():
        pytest.skip(f"No demo policy for {domain_id}")
    text = policy_path.read_text(encoding="utf-8")
    result = extract_obligations(text, domain_id)
    assert len(result["obligations"]) >= 1


@pytest.mark.parametrize("domain_id", list(DOMAIN_CONFIG.keys()))
def test_validation_passes(domain_id: str) -> None:
    cfg = DOMAIN_CONFIG[domain_id]
    rules_path = ROOT / cfg["rules_file"]
    if not rules_path.exists():
        pytest.skip(f"No rules for {domain_id}")
    report = run_validation_for_domain(domain_id, rules_path, "outputs/test.json")
    assert report.status == "Passed", f"{domain_id}: {report.failed} failed"
    assert report.passed == report.total


def test_list_domains_returns_eight() -> None:
    assert len(list_domains()) == 8


def test_procurement_evaluator() -> None:
    rules = yaml.safe_load((ROOT / "rules/procurement_policy.yaml").read_text(encoding="utf-8"))
    r = evaluate_entity("procurement", {"purchase_amount_inr": 750_000}, rules)
    assert r.get("elevated") is True