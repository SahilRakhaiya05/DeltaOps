"""Product dataset seeding tests."""

from pathlib import Path

from core.case_engine import CaseEngine
from core.case_store import CaseStore
from core.domain_registry import DOMAIN_CONFIG
from core.product_seed import DOMAIN_CASE_IDS, ensure_product_dataset

ROOT = Path(__file__).resolve().parents[1]


def test_ensure_product_dataset_seeds_missing_domains(tmp_path: Path) -> None:
    store = CaseStore(tmp_path / "data")
    engine = CaseEngine(store, ROOT)
    result = ensure_product_dataset(store, engine, ROOT)
    assert result["total_cases"] == len(DOMAIN_CONFIG)
    assert result["domains_covered"] == len(DOMAIN_CONFIG)
    assert len(result["seeded_domains"]) == len(DOMAIN_CONFIG)

    for domain_id, case_id in DOMAIN_CASE_IDS.items():
        case = store.get(case_id)
        assert case is not None, f"Missing case for {domain_id}"
        assert case["domain"] == domain_id


def test_ensure_product_dataset_idempotent(tmp_path: Path) -> None:
    store = CaseStore(tmp_path / "data2")
    engine = CaseEngine(store, ROOT)
    first = ensure_product_dataset(store, engine, ROOT)
    second = ensure_product_dataset(store, engine, ROOT)
    assert len(first["seeded_domains"]) == len(DOMAIN_CONFIG)
    assert second["seeded_domains"] == []
    assert second["total_cases"] == first["total_cases"]