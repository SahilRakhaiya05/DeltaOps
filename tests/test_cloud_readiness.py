"""Cloud readiness API tests."""

from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_cloud_readiness_endpoint() -> None:
    res = client.get("/api/uipath/cloud-readiness")
    assert res.status_code == 200
    data = res.json()
    assert "steps" in data
    assert "progress" in data
    assert any(s["id"] == "cli" for s in data["steps"])


def test_studio_links_endpoint() -> None:
    res = client.get("/api/uipath/studio")
    assert res.status_code == 200
    data = res.json()
    assert "designer_url" in data or "message" in data