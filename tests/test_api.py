"""API endpoint smoke tests."""

from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_intake_endpoint() -> None:
    response = client.post(
        "/intake",
        json={
            "source_type": "api",
            "raw_text": "KYC policy update for customer onboarding.",
        },
    )
    assert response.status_code == 200
    assert response.json()["domain"] == "banking_kyc"


def test_obligations_endpoint() -> None:
    response = client.post(
        "/obligations",
        json={
            "raw_text": "Customers above INR 1,000,000 need enhanced KYC. Missing documents create exception.",
        },
    )
    assert response.status_code == 200
    assert len(response.json()["obligations"]) >= 2