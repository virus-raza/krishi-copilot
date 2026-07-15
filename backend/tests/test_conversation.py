from pathlib import Path

import pytest
from fastapi.testclient import TestClient

try:
    from backend.app.api.dependencies import get_conversation_repository, get_session_repository
    from backend.app.database.sqlite import initialize_database, sqlite_connection
    from backend.app.main import app
    from backend.app.repositories.conversation_repository import ConversationRepository
    from backend.app.repositories.session_repository import SessionRepository
except ModuleNotFoundError:
    from app.api.dependencies import get_conversation_repository, get_session_repository
    from app.database.sqlite import initialize_database, sqlite_connection
    from app.main import app
    from app.repositories.conversation_repository import ConversationRepository
    from app.repositories.session_repository import SessionRepository


@pytest.fixture()
def client() -> TestClient:
    test_database_dir = Path("storage/test-databases")
    test_database_dir.mkdir(parents=True, exist_ok=True)
    database_url = f"sqlite:///{test_database_dir / 'test_conversation_contract.db'}"
    initialize_database(database_url)
    with sqlite_connection(database_url) as connection:
        connection.execute("DELETE FROM conversation_messages")
        connection.execute("DELETE FROM feedback")
        connection.execute("DELETE FROM diagnosis_sessions")

    app.dependency_overrides[get_session_repository] = lambda: SessionRepository(database_url)
    app.dependency_overrides[get_conversation_repository] = lambda: ConversationRepository(database_url)
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_conversation_message_lifecycle(client: TestClient) -> None:
    session = client.post(
        "/api/v1/sessions",
        json={"language": "en", "input_type": "text", "query_text": "Hello"},
    ).json()

    create_response = client.post(
        f"/api/v1/sessions/{session['id']}/conversation/messages",
        json={
            "role": "user",
            "content": "My rice leaves are yellow.",
            "language": "en",
            "metadata": {"source": "manual"},
        },
    )

    assert create_response.status_code == 201
    assert create_response.json()["role"] == "user"

    list_response = client.get(f"/api/v1/sessions/{session['id']}/conversation")
    assert list_response.status_code == 200
    payload = list_response.json()
    assert payload["total"] == 1
    assert payload["messages"][0]["content"] == "My rice leaves are yellow."


def test_conversation_requires_existing_session(client: TestClient) -> None:
    response = client.post(
        "/api/v1/sessions/missing/conversation/messages",
        json={"role": "user", "content": "Hello"},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "SESSION_NOT_FOUND"
