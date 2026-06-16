"""Record UiPath Labs import status after Cloud deployment."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "labs_import_status.json"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--status", choices=["pending", "success", "failed"], default="pending")
    parser.add_argument("--folder", default="")
    parser.add_argument("--notes", default="")
    args = parser.parse_args()

    checklist_path = ROOT / "uipath" / "labs" / "import_checklist.json"
    checklist = json.loads(checklist_path.read_text(encoding="utf-8")) if checklist_path.exists() else {}

    payload = {
        "status": args.status,
        "folder": args.folder,
        "notes": args.notes,
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "checklist_version": checklist.get("estimatedMinutes"),
        "playbook": "docs/LABS_IMPORT_PLAYBOOK.md",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Recorded: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())