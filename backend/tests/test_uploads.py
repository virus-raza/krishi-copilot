from pathlib import Path

from fastapi.testclient import TestClient

try:
    from backend.app.main import app
except ModuleNotFoundError:
    from app.main import app


def test_upload_accepts_supported_image() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/v1/uploads",
        files={"file": ("leaf.jpg", b"fake image bytes", "image/jpeg")},
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["uri"].startswith("upload://")
    assert payload["content_type"] == "image/jpeg"
    assert payload["size_bytes"] == len(b"fake image bytes")

    uploaded_path = Path(payload["path"])
    assert uploaded_path.exists()
    uploaded_path.unlink()


def test_upload_rejects_unsupported_media_type() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/v1/uploads",
        files={"file": ("notes.txt", b"not media", "text/plain")},
    )

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_MEDIA_TYPE"
