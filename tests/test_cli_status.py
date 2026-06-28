"""UiPath CLI status parsing tests."""

from scripts.uipath_cli import is_logged_in, parse_login_payload


SAMPLE_LOGGED_IN = """{
  "Result": "Success",
  "Code": "LoginStatus",
  "Data": {
    "Status": "Logged in",
    "Organization": "uipatmqossbo",
    "Tenant": "DefaultTenant"
  }
}"""


def test_parse_login_payload() -> None:
    data = parse_login_payload(SAMPLE_LOGGED_IN)
    assert data["Status"] == "Logged in"
    assert data["Organization"] == "uipatmqossbo"


def test_is_logged_in() -> None:
    assert is_logged_in(SAMPLE_LOGGED_IN) is True
    assert is_logged_in('{"Data":{"Status":"Not logged in"}}') is False