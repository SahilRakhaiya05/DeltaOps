"""CaseStore resilience tests."""

from __future__ import annotations

import json
from pathlib import Path

from core.case_store import CaseStore


def test_case_store_skips_empty_and_corrupt_files(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    cases_dir = data_dir / "cases"
    cases_dir.mkdir(parents=True)

    good = {
        "case_id": "DOP-2026-GOOD",
        "title": "Valid case",
        "status": "Closed",
        "updated_at": "2026-06-28T10:00:00+00:00",
    }
    (cases_dir / "DOP-2026-GOOD.json").write_text(json.dumps(good), encoding="utf-8")
    (cases_dir / "DOP-2026-EMPTY.json").write_text("", encoding="utf-8")
    (cases_dir / "DOP-2026-BAD.json").write_text("{not json", encoding="utf-8")
    data_dir.mkdir(exist_ok=True)
    (data_dir / "case_index.json").write_text(
        json.dumps(["DOP-2026-GOOD", "DOP-2026-EMPTY", "DOP-2026-BAD"]),
        encoding="utf-8",
    )

    store = CaseStore(data_dir)
    cases = store.list_all()

    assert len(cases) == 1
    assert cases[0]["case_id"] == "DOP-2026-GOOD"
    assert store.dashboard_stats()["total_cases"] == 1
    assert "DOP-2026-GOOD" in store._read_index()
    assert "DOP-2026-EMPTY" not in store._read_index()
    assert "DOP-2026-BAD" not in store._read_index()