from fastapi.testclient import TestClient

try:
    from backend.app.main import app
except ModuleNotFoundError:
    from app.main import app


def test_capabilities_contract() -> None:
    client = TestClient(app)
    response = client.get("/api/v1/capabilities")

    assert response.status_code == 200
    payload = response.json()
    assert "en" in payload["supported_languages"]
    assert "image" in payload["supported_modalities"]
    assert "diagnosis_sessions" in payload["planned_features"]
    assert "session_persistence_contracts" in payload["enabled_features"]
    assert "rag_scaffolding" in payload["enabled_features"]
    assert "vision_contracts" in payload["enabled_features"]
    assert "speech_contracts" in payload["enabled_features"]
    assert "weather_contracts" in payload["enabled_features"]
    assert "conversation_memory_contracts" in payload["enabled_features"]
    assert "ai_orchestrator_scaffold" in payload["enabled_features"]
    assert "mock_diagnosis" in payload["enabled_features"]
    assert "feedback_collection" in payload["enabled_features"]


def test_request_id_is_echoed() -> None:
    client = TestClient(app)
    response = client.get("/api/v1/health", headers={"X-Request-ID": "test-request-id"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "test-request-id"


def test_not_found_error_contract() -> None:
    client = TestClient(app)
    response = client.get("/api/v1/missing")

    assert response.status_code == 404
    payload = response.json()
    assert payload["error"]["code"] == "HTTP_404"
    assert payload["request_id"]
