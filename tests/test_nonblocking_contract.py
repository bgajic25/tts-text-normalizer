"""Direct tests for the project's headline guarantee: a normalization
problem must NEVER crash the pipeline or destroy content — the original
text (or token) is preserved and the problem is logged.

The guarantee is implemented at three levels, each tested here:
1. ``@safe_replacement`` — a failing replacement keeps the matched token.
2. ``_load_json_data`` — a missing/broken data file degrades to ``{}``.
3. The API endpoint — an internal error still answers 200 with the
   original text, marked ``applied: false``.
"""
import logging
import re

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.normalizers.common.base_handler import (
    LanguageBaseHandler,
    safe_replacement,
)
from app.normalizers.factory import normalizer_factory


class ExplodingHandler(LanguageBaseHandler):
    """Matches every number and always fails to replace it."""

    pattern = re.compile(r"\d+")

    @safe_replacement
    def _replace(self, *groups: str) -> str:
        raise RuntimeError("boom")


class TestSafeReplacement:
    def test_failing_replacement_keeps_original_token(self, caplog):
        handler = ExplodingHandler()
        with caplog.at_level(logging.WARNING):
            assert handler.handle("take 42 and 7") == "take 42 and 7"
        assert "boom" in caplog.text

    def test_oversized_number_token_is_preserved_not_zeroed(self):
        # Exceeds Python's int()-conversion digit limit inside
        # _parse_amount; the token must come through verbatim.
        from app.normalizers.en.strategy import EnglishNormalizerStrategy

        digits = "9" * 9000
        assert digits in EnglishNormalizerStrategy().normalize(digits)


class TestDataLoading:
    def test_missing_data_file_degrades_to_empty(self, caplog):
        with caplog.at_level(logging.ERROR):
            data = LanguageBaseHandler._load_json_data("does-not-exist.json")
        assert data == {}
        assert "does-not-exist.json" in caplog.text

    def test_handler_with_no_data_is_a_noop(self):
        from app.normalizers.common.measurement_handler import (
            BaseMeasurementHandler,
        )

        class NoDataMeasurementHandler(BaseMeasurementHandler):
            measurements_file = "does-not-exist.json"

        handler = NoDataMeasurementHandler()
        assert handler.handle("5 km and 25°C") == "5 km and 25°C"


class BrokenStrategy:
    def normalize(self, text: str) -> str:
        raise RuntimeError("strategy exploded")


class TestApiErrorPath:
    @pytest.fixture
    def broken_language(self):
        # Inject a strategy whose normalize() always raises; the endpoint
        # resolves instances through the factory cache.
        normalizer_factory._cache["zz"] = BrokenStrategy()
        normalizer_factory._strategies["zz"] = BrokenStrategy
        yield
        normalizer_factory._cache.pop("zz", None)
        normalizer_factory._strategies.pop("zz", None)

    def test_internal_error_returns_200_with_original_text(
        self, broken_language, caplog
    ):
        with TestClient(app) as client, caplog.at_level(logging.ERROR):
            response = client.post(
                "/api/v1/zz/normalize", json={"text": "unchanged"}
            )
        assert response.status_code == 200
        body = response.json()
        assert body["normalized_text"] == "unchanged"
        assert body["applied"] is False
        assert "Normalization failed" in caplog.text
