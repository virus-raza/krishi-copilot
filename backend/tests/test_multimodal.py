from fastapi.testclient import TestClient

try:
    from backend.app.main import app
except ModuleNotFoundError:
    from app.main import app


def test_vision_stub_accepts_supported_image_type() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/v1/vision/analyze",
        json={
            "image": {
                "uri": "uploads/demo-rice.jpg",
                "content_type": "image/jpeg",
                "size_bytes": 1200,
            },
            "language": "en",
            "crop_hint": "rice",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "stubbed"
    assert payload["provider"] == "stub_vision"
    assert payload["result"]["crop"] == "rice"


def test_vision_rejects_unsupported_image_type() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/v1/vision/analyze",
        json={
            "image": {
                "uri": "uploads/demo.txt",
                "content_type": "text/plain",
            },
            "language": "en",
        },
    )

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_IMAGE_TYPE"


def test_speech_stub_accepts_supported_audio_type() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/v1/speech/transcribe",
        json={
            "audio": {
                "uri": "uploads/demo.webm",
                "content_type": "audio/webm",
                "size_bytes": 2048,
            },
            "expected_language": "bn",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "stubbed"
    assert payload["provider"] == "stub_speech"
    assert payload["result"]["detected_language"] == "bn"


def test_weather_stub_returns_normalized_context() -> None:
    client = TestClient(app)
    response = client.post(
        "/api/v1/weather/context",
        json={
            "latitude": 22.57,
            "longitude": 88.36,
            "location_name": "Kolkata demo farm",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "stub_weather"
    assert payload["result"]["location_name"] == "Kolkata demo farm"
