"""Quick golden-path verification without starting the server."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from api.main import app


def main() -> None:
    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200, health.text

    home = client.get("/")
    assert home.status_code == 200
    assert "DeltaOps" in home.text

    stats = client.get("/api/dashboard/stats")
    assert stats.status_code == 200
    assert "open_cases" in stats.json()

    policy = (ROOT / "sample_data/policy_change_examples/kyc_policy_update.txt").read_text(encoding="utf-8")
    created = client.post("/api/cases", json={"raw_text": policy, "source_type": "api"})
    assert created.status_code == 200, created.text
    case = created.json()
    print(f"Created {case['case_id']} — {case['status']}")

    if case.get("status") == "HumanReviewRequired":
        approved = client.post(
            f"/api/cases/{case['case_id']}/approve",
            json={"decision": "Approved", "reviewer": "Compliance Lead"},
        )
        assert approved.status_code == 200, approved.text
        case = approved.json()
        print(f"Approved — {case['status']}")

    assert case.get("deployment"), "missing deployment"
    assert case.get("audit_pack") or case.get("status") == "Closed", "missing audit pack"
    print("Golden path OK")


if __name__ == "__main__":
    main()