"""Persistent case storage for DeltaOps."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class CaseStore:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.cases_dir = data_dir / "cases"
        self.cases_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = data_dir / "case_index.json"
        if not self.index_path.exists():
            self._write_index([])
        self._rebuild_index()

    def _read_index(self) -> list[str]:
        try:
            raw = self.index_path.read_text(encoding="utf-8").strip()
            if not raw:
                return []
            return json.loads(raw)
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Corrupt case index — rebuilding: %s", exc)
            return []

    def _write_index(self, case_ids: list[str]) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.index_path.write_text(json.dumps(sorted(set(case_ids)), indent=2), encoding="utf-8")

    def _load_case_file(self, path: Path) -> dict[str, Any] | None:
        if not path.exists() or path.stat().st_size == 0:
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
            logger.warning("Skipping corrupt case file %s: %s", path.name, exc)
            return None

    def _rebuild_index(self) -> None:
        """Sync index with readable case files; drop stale or corrupt entries."""
        valid_ids: list[str] = []
        for path in sorted(self.cases_dir.glob("*.json")):
            case = self._load_case_file(path)
            if case and case.get("case_id"):
                valid_ids.append(case["case_id"])
        index = self._read_index()
        merged = sorted(set(index) | set(valid_ids))
        readable = [cid for cid in merged if self._load_case_file(self.cases_dir / f"{cid}.json")]
        if readable != index:
            self._write_index(readable)

    def save(self, case: dict[str, Any]) -> dict[str, Any]:
        case_id = case["case_id"]
        case["updated_at"] = datetime.now(timezone.utc).isoformat()
        path = self.cases_dir / f"{case_id}.json"
        path.write_text(json.dumps(case, indent=2), encoding="utf-8")
        index = self._read_index()
        if case_id not in index:
            index.append(case_id)
            self._write_index(index)
        return case

    def get(self, case_id: str) -> dict[str, Any] | None:
        return self._load_case_file(self.cases_dir / f"{case_id}.json")

    def list_all(self) -> list[dict[str, Any]]:
        cases: list[dict[str, Any]] = []
        for case_id in self._read_index():
            case = self.get(case_id)
            if case:
                cases.append(case)
        return sorted(cases, key=lambda c: c.get("updated_at", ""), reverse=True)

    def dashboard_stats(self) -> dict[str, int]:
        cases = self.list_all()
        return {
            "open_cases": sum(1 for c in cases if c.get("status") not in ("Closed", "Rejected")),
            "high_risk_pending": sum(
                1 for c in cases
                if c.get("status") == "HumanReviewRequired"
            ),
            "auto_staged": sum(1 for c in cases if c.get("status") in ("Staged", "Deployed")),
            "failed_validations": sum(1 for c in cases if c.get("status") == "ValidationFailed"),
            "total_cases": len(cases),
        }