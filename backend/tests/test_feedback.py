from pathlib import Path

import pytest
from fastapi.testclient import TestClient

try:
    from backend.app.api.dependencies import get_feedback_repository, get_session_repository
    from backend.app.database.sqlite import initialize_database, sqlite_connection
    from backend.app.main import app
    from backend.app.repositories.feedback_repository import FeedbackRepository
    from backend.app.repositories.session_repository import SessionRepository
except ModuleNotFoundError:
    from app.api.dependencies import get_feedback_repository, get_session_repository
    from app.database.sqlite import initialize_database, sqlite_connection
    from app.main import app
    from app.repositories.feedback_repository import FeedbackRepository
    from app.repositories.session_repository import SessionRepository


@pytest.fixture()
def client() -> TestClient:
    test_database_dir = Path("storage/test-databases")
    test_database_dir.mkdir(parents=True, exist_ok=True)
    database_url = f"sqlite:///{test_database_dir / 'test_feedback_contract.db'}"
    initialize_database(database_url)
    with sqlite_connection(database_url) as connection:
        connection.execute("DELETE FROM feedback")
        connection.execute("DELETE FROM conversation_messages")
        connection.execute("DELETE FROM diagnosis_sessions")

    app.dependency_overrides[get_session_repository] = lambda: SessionRepository(database_url)
    app.dependency_overrides[get_feedback_repository] = lambda: FeedbackRepository(database_url)
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_feedback_lifecycle(client: TestClient) -> None:
    session = client.post(
        "/api/v1/sessions",
        json={"language": "en", "input_type": "text", "query_text": "Yellow leaves"},
    ).json()

    create_response = client.post(
        f"/api/v1/sessions/{session['id']}/feedback",
        json={"rating": "useful", "comment": "Clear next steps"},
    )

    assert create_response.status_code == 201
    assert create_response.json()["rating"] == "useful"

    list_response = client.get(f"/api/v1/sessions/{session['id']}/feedback")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1


def test_feedback_requires_existing_session(client: TestClient) -> None:
    response = client.post(
        "/api/v1/sessions/missing/feedback",
        json={"rating": "incorrect"},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "SESSION_NOT_FOUND"
