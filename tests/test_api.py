"""API contract tests for the non-blocking normalization service.

Contract:
- POST /api/v1/{lang}/normalize always answers 200 for well-formed requests:
  unsupported languages and empty text echo the original text back, marked
  with applied=false plus a detail so callers can detect the degradation.
  Language codes are case-insensitive.
- Only truly malformed requests (missing "text" field, text longer than
  MAX_TEXT_LENGTH) get a 422; oversized bodies get a 413 before parsing.
- GET /api/v1/languages lists every supported code.
- GET /health is a liveness endpoint.
"""
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

#: Derived from the language packages on disk rather than hardcoded, so
#: adding a language does not mean editing this file (one more place to
#: forget). It still catches BOTH failure directions: a package that was
#: never registered with the factory, and a registration with no package.
_NORMALIZERS_DIR = Path(__file__).parent.parent / "app" / "normalizers"
ALL_LANGUAGES = {
    path.name
    for path in _NORMALIZERS_DIR.iterdir()
    if path.is_dir()
    and len(path.name) == 2
    and (path / "strategy.py").exists()
}


def test_normalize_english_integer():
    with TestClient(app) as client:
        response = client.post("/api/v1/en/normalize", json={"text": "42"})
    assert response.status_code == 200
    # TTSCleanupHandler splits num2words hyphens ("forty-two" -> "forty two").
    assert response.json() == {
        "normalized_text": "forty two", "applied": True, "detail": None,
    }


def test_unsupported_language_echoes_text_marked_not_applied():
    # Strictly non-blocking: unknown language must not 404, it echoes input —
    # but marked applied=false so callers can detect the degradation.
    with TestClient(app) as client:
        response = client.post("/api/v1/xx/normalize", json={"text": "hi"})
    assert response.status_code == 200
    body = response.json()
    assert body["normalized_text"] == "hi"
    assert body["applied"] is False
    assert "not supported" in body["detail"]


def test_empty_text_is_allowed_and_echoed():
    with TestClient(app) as client:
        response = client.post("/api/v1/en/normalize", json={"text": ""})
    assert response.status_code == 200
    assert response.json() == {
        "normalized_text": "", "applied": True, "detail": None,
    }


def test_language_code_is_case_insensitive():
    with TestClient(app) as client:
        response = client.post("/api/v1/EN/normalize", json={"text": "42"})
    assert response.status_code == 200
    # TTSCleanupHandler splits num2words hyphens ("forty-two" -> "forty two").
    assert response.json() == {
        "normalized_text": "forty two", "applied": True, "detail": None,
    }


def test_text_over_max_length_is_rejected():
    from app.schemas.normalization import MAX_TEXT_LENGTH
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/en/normalize", json={"text": "a" * (MAX_TEXT_LENGTH + 1)}
        )
    assert response.status_code == 422


def test_oversized_body_is_rejected_before_parsing():
    from app.main import MAX_BODY_BYTES
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/en/normalize",
            content=b'{"text": "' + b"a" * MAX_BODY_BYTES + b'"}',
            headers={"content-type": "application/json"},
        )
    assert response.status_code == 413


def test_oversized_chunked_body_is_rejected():
    # A generator body is sent with Transfer-Encoding: chunked and no
    # Content-Length — the limit must hold while streaming, not just via
    # the header check.
    from app.main import MAX_BODY_BYTES

    def body():
        chunk = b"a" * 65536
        for _ in range(MAX_BODY_BYTES // 65536 + 2):
            yield chunk

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/en/normalize",
            content=body(),
            headers={"content-type": "application/json"},
        )
    assert response.status_code == 413


def test_missing_text_field_is_rejected():
    with TestClient(app) as client:
        response = client.post("/api/v1/en/normalize", json={})
    assert response.status_code == 422


def test_languages_endpoint_lists_every_language_package():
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


def test_openapi_version_matches_pyproject():
    """app.__version__ is the runtime source of truth (the image installs
    with --no-root, so package metadata is unavailable); this keeps it from
    drifting away from pyproject.toml."""
    from pathlib import Path

    import tomllib

    from app import __version__

    pyproject = Path(__file__).parent.parent / "pyproject.toml"
    with pyproject.open("rb") as f:
        declared = tomllib.load(f)["tool"]["poetry"]["version"]

    assert __version__ == declared
    with TestClient(app) as client:
        schema = client.get("/openapi.json").json()
    assert schema["info"]["version"] == declared
