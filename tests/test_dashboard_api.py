"""Dashboard and case management API tests."""

from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_home_page() -> None:
    res = client.get("/")
    assert res.status_code == 200


def test_spa_fallback_routes() -> None:
    """Browser deep-links should return the SPA shell, not raw JSON 404."""
    for path in ("/cases", "/overview", "/intake", "/platform"):
        res = client.get(path)
        assert res.status_code == 200
        assert "DeltaOps" in res.text


def test_favicon() -> None:
    res = client.get("/favicon.ico")
    assert res.status_code == 200


def test_dashboard_stats() -> None:
    res = client.get("/api/dashboard/stats")
    assert res.status_code == 200
    assert "open_cases" in res.json()


def test_list_cases() -> None:
    res = client.get("/api/cases")
    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_create_and_get_case() -> None:
    res = client.post("/api/cases", json={
        "raw_text": "KYC policy: customers above INR 1,000,000 need enhanced KYC before onboarding. Domain: banking_kyc",
        "source_type": "api",
    })
    assert res.status_code == 200
    case = res.json()
    assert "case_id" in case

    detail = client.get(f"/api/cases/{case['case_id']}")
    assert detail.status_code == 200


def test_sample_policies() -> None:
    res = client.get("/api/sample-policies")
    assert res.status_code == 200
    assert "kyc_policy_update" in res.json()


def test_dashboard_activity() -> None:
    res = client.get("/api/dashboard/activity")
    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_dashboard_domain_breakdown() -> None:
    res = client.get("/api/dashboard/domain-breakdown")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 8
    assert "display_name" in data[0]
    assert "theme" in data[0]


def test_domain_detail() -> None:
    res = client.get("/api/domains/banking_kyc/detail")
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == "banking_kyc"
    assert data["primary_bot"] == "CustomerOnboardingBot"
    assert "automations" in data


def test_case_workspace() -> None:
    create = client.post("/api/cases", json={
        "raw_text": "KYC policy update. Domain: banking_kyc",
        "source_type": "api",
    })
    case_id = create.json()["case_id"]
    res = client.get(f"/api/cases/{case_id}/workspace")
    assert res.status_code == 200
    ws = res.json()
    assert "pipeline" in ws
    assert "domain" in ws
    assert len(ws["pipeline"]["stages"]) == 9


def test_run_domain_demo() -> None:
    res = client.post("/api/domains/hr/run")
    assert res.status_code == 200
    data = res.json()
    assert data["domain"] == "hr"
    assert "case_id" in data


def test_process_domain_change() -> None:
    res = client.post("/api/domains/procurement/process")
    assert res.status_code == 200
    assert res.json()["domain"] == "procurement"


def test_product_status() -> None:
    res = client.get("/api/product/status")
    assert res.status_code == 200
    data = res.json()
    assert data["domains_total"] == 8
    assert "cases_total" in data
    assert len(data["domain_breakdown"]) == 8