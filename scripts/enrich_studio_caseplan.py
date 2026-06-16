"""Add Studio Web-required entry/exit rules to the Maestro Case skeleton."""
from __future__ import annotations

import json
import random
import string
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASEPLAN = ROOT / "uipath" / "solution" / "DeltaOps" / "DeltaOpsMaestroCase" / "caseplan.json"

PRIMARY_STAGES = [
    "Stage_intake",
    "Stage_oblig",
    "Stage_impact",
    "Stage_remed",
    "Stage_patch",
    "Stage_valid",
    "Stage_govern",
    "Stage_deploy",
    "Stage_audit",
]


def _id(prefix: str) -> str:
    suffix = "".join(random.choices(string.ascii_letters + string.digits, k=6))
    return f"{prefix}{suffix}"


def _entry_condition(display: str, rule: dict, *, interrupting: bool = False) -> dict:
    return {
        "id": _id("Condition_"),
        "displayName": display,
        "isInterrupting": interrupting,
        "rules": [[rule]],
    }


def _exit_condition(display: str, rule: dict, *, marks_complete: bool = True) -> dict:
    return {
        "id": _id("Condition_"),
        "displayName": display,
        "type": "exit-only",
        "marksStageComplete": marks_complete,
        "rules": [[rule]],
    }


def enrich(caseplan: dict) -> dict:
    nodes = {n["id"]: n for n in caseplan.get("nodes", []) if "id" in n}

    caseplan.setdefault("metadata", {})
    caseplan["metadata"]["caseExitRules"] = [
        {
            "id": _id("Condition_"),
            "displayName": "All required stages complete",
            "marksCaseComplete": True,
            "rules": [[{"id": _id("Rule_"), "rule": "required-stages-completed"}]],
        }
    ]

    for index, stage_id in enumerate(PRIMARY_STAGES):
        node = nodes.get(stage_id)
        if not node or node.get("type") != "case-management:Stage":
            continue
        data = node.setdefault("data", {})

        if index == 0:
            data["entryConditions"] = [
                _entry_condition(
                    "Case entered",
                    {"id": _id("Rule_"), "rule": "case-entered"},
                )
            ]
        else:
            prev = PRIMARY_STAGES[index - 1]
            data["entryConditions"] = [
                _entry_condition(
                    f"After {prev}",
                    {
                        "id": _id("Rule_"),
                        "rule": "selected-stage-completed",
                        "selectedStageId": prev,
                    },
                )
            ]

        data["exitConditions"] = [
            _exit_condition(
                "Stage complete",
                {"id": _id("Rule_"), "rule": "required-tasks-completed"},
            )
        ]

    return caseplan


def main() -> int:
    if not CASEPLAN.exists():
        print(f"MISSING: {CASEPLAN}")
        return 1
    caseplan = json.loads(CASEPLAN.read_text(encoding="utf-8"))
    enriched = enrich(caseplan)
    CASEPLAN.write_text(json.dumps(enriched, indent=2), encoding="utf-8")
    print(f"Enriched studio caseplan: {CASEPLAN.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())