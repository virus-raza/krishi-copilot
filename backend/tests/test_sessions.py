from pathlib import Path
import pytest
from fastapi.testclient import TestClient

try:
    from backend.app.api.dependencies import get_session_repository
    from backend.app.database.sqlite import initialize_database, sqlite_connection
    from backend.app.main import app
    from backend.app.repositories.session_repository import SessionRepository
except ModuleNotFoundError:
    from app.api.dependencies import get_session_repository
    from app.database.sqlite import initialize_database, sqlite_connection
    from app.main import app
    from app.repositories.session_repository import SessionRepository


@pytest.fixture()
def client() -> TestClient:
    test_database_dir = Path("storage/test-databases")
    test_database_dir.mkdir(parents=True, exist_ok=True)
    database_url = f"sqlite:///{test_database_dir / 'test_sessions_contract.db'}"
    initialize_database(database_url)
    with sqlite_connection(database_url) as connection:
        connection.execute("DELETE FROM feedback")
        connection.execute("DELETE FROM diagnosis_sessions")

    def override_repository() -> SessionRepository:
        return SessionRepository(database_url)

    app.dependency_overrides[get_session_repository] = override_repository
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_create_session(client: TestClient) -> None:
    response = client.post(
        "/api/v1/sessions",
        json={
            "language": "en",
            "crop": "Rice",
            "input_type": "text",
            "query_text": "Leaves are turning yellow",
            "location_name": "Demo farm",
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["id"]
    assert payload["crop"] == "Rice"
    assert payload["status"] == "ready_for_analysis"
    assert payload["confidence"] is None


def test_list_and_get_session(client: TestClient) -> None:
    created = client.post(
        "/api/v1/sessions",
        json={"language": "hi", "input_type": "text", "query_text": "Test query"},
    ).json()

    list_response = client.get("/api/v1/sessions")
    assert list_response.status_code == 200
    assert list_response.json()["total"] == 1

    get_response = client.get(f"/api/v1/sessions/{created['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["language"] == "hi"


def test_update_session(client: TestClient) -> None:
    created = client.post(
        "/api/v1/sessions",
        json={"language": "en", "input_type": "text"},
    ).json()

    response = client.patch(
        f"/api/v1/sessions/{created['id']}",
        json={"crop": "Tomato", "status": "needs_clarification"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["crop"] == "Tomato"
    assert payload["status"] == "needs_clarification"


def test_missing_session_uses_error_contract(client: TestClient) -> None:
    response = client.get("/api/v1/sessions/not-found")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "SESSION_NOT_FOUND"
