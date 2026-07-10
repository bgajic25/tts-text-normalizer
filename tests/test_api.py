"""API contract tests for the non-blocking normalization service.

Contract:
- POST /api/v1/{lang}/normalize always answers 200 for well-formed requests:
  unsupported languages and empty text echo the original text back.
  Language codes are case-insensitive.
- Only truly malformed requests (e.g. missing "text" field) get a 422.
- GET /api/v1/languages lists all 16 supported codes.
- GET /health is a liveness endpoint.
"""
from fastapi.testclient import TestClient

from app.main import app

ALL_LANGUAGES = {
    "en", "de", "sr", "hr", "ne", "fr", "it", "es",
    "pt", "ca", "sl", "pl", "ru", "hu", "el", "mt",
}


def test_normalize_english_integer():
    with TestClient(app) as client:
        response = client.post("/api/v1/en/normalize", json={"text": "42"})
    assert response.status_code == 200
    # TTSCleanupHandler splits num2words hyphens ("forty-two" -> "forty two").
    assert response.json() == {"normalized_text": "forty two"}


def test_unsupported_language_echoes_text():
    # Strictly non-blocking: unknown language must not 404, it echoes input.
    with TestClient(app) as client:
        response = client.post("/api/v1/xx/normalize", json={"text": "hi"})
    assert response.status_code == 200
    assert response.json() == {"normalized_text": "hi"}


def test_empty_text_is_allowed_and_echoed():
    with TestClient(app) as client:
        response = client.post("/api/v1/en/normalize", json={"text": ""})
    assert response.status_code == 200
    assert response.json() == {"normalized_text": ""}


def test_language_code_is_case_insensitive():
    with TestClient(app) as client:
        response = client.post("/api/v1/EN/normalize", json={"text": "42"})
    assert response.status_code == 200
    # TTSCleanupHandler splits num2words hyphens ("forty-two" -> "forty two").
    assert response.json() == {"normalized_text": "forty two"}


def test_missing_text_field_is_rejected():
    with TestClient(app) as client:
        response = client.post("/api/v1/en/normalize", json={})
    assert response.status_code == 422


def test_languages_endpoint_lists_all_16_codes():
    with TestClient(app) as client:
        response = client.get("/api/v1/languages")
    assert response.status_code == 200
    body = response.json()
    assert "languages" in body
    assert set(body["languages"]) == ALL_LANGUAGES


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
