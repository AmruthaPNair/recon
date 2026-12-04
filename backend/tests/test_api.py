from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_policy_endpoint_returns_friday_warning() -> None:
    response = client.post(
        "/api/policy/check",
        json={"action": "production deployment", "day": "Friday", "approval_status": None},
    )
    assert response.status_code == 200
    assert response.json()["decision"] == "warning"


def test_ask_endpoint_returns_policy_aware_scenario_response(monkeypatch) -> None:
    monkeypatch.setattr("app.services.llm_harness.get_settings", lambda: type("Settings", (), {"openai_api_key": None})())
    response = client.post("/api/ask", json={"user_question": "Can I merge my fix to main on Friday?"})
    assert response.status_code == 200
    body = response.json()
    assert body["provider"] == "mock"
    assert body["decision"] == "warning"
    assert body["relevant_policies"]


def test_api_validation_errors_are_reported() -> None:
    assert client.post("/api/ask", json={"user_question": ""}).status_code == 422
    assert client.post("/api/policy/check", json={"action": ""}).status_code == 422
    assert client.post("/api/policy/check", json={"day": "Friday"}).status_code == 422


def test_llm_provider_failure_is_reported_as_gateway_error(monkeypatch) -> None:
    def fail_request(_question: str) -> dict:
        raise RuntimeError("OpenAI request failed")

    monkeypatch.setattr("app.api.routes.ask_recon", fail_request)
    response = client.post("/api/ask", json={"user_question": "Can I deploy today?"})
    assert response.status_code == 502
    assert "OpenAI request failed" in response.json()["detail"]


def test_unknown_guideline_topic_returns_available_policy_context() -> None:
    response = client.get("/api/guidelines", params={"topic": "unmatched subject"})
    assert response.status_code == 200
    assert len(response.json()["policies"]) > 0
