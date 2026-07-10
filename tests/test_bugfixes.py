"""Regression tests for decimal, currency, and date handling bugs.

These tests were written BEFORE the bugs were fixed (they were the acceptance
criteria for the app/normalizers/common/ refactor) and all pass since that
refactor landed. They guard against reintroducing:
- Decimals with a leading zero after the separator lose the zero
  ("3.05" -> "three point five").
- Numbers with >3 digits after a single separator are misread as
  thousands-separated integers ("3.14159" -> "three hundred and fourteen
  thousand ...") instead of decimals read digit-by-digit.
- Trailing zeros in decimals are collapsed/read as tens
  ("3.50" -> "three point fifty").
- Single-digit currency cents are read as units instead of tens of cents
  ("€1.5" -> "one euro and five cents" instead of "... fifty cents").
- English dot-date phrasing lacks the leading article
  ("25.12.2023" -> "twenty-fifth of December ..." instead of
  "the twenty-fifth of December ...").
"""
import pytest

from app.normalizers.de.strategy import GermanNormalizerStrategy
from app.normalizers.en.strategy import EnglishNormalizerStrategy
from app.normalizers.fr.strategy import FrenchNormalizerStrategy


@pytest.fixture(scope="module")
def en():
    return EnglishNormalizerStrategy()


@pytest.fixture(scope="module")
def de():
    return GermanNormalizerStrategy()


@pytest.fixture(scope="module")
def fr():
    return FrenchNormalizerStrategy()


class TestEnglishDecimals:
    def test_decimal_with_leading_zero_digit(self, en):
        # Digits after the decimal point must be read individually.
        assert en.normalize("3.05") == "three point zero five"

    def test_long_decimal_read_digit_by_digit(self, en):
        # A single separator with more than 3 digits after it is a decimal,
        # not a thousands-separated integer.
        assert (
            en.normalize("Pi is 3.14159.")
            == "Pi is three point one four one five nine."
        )

    def test_decimal_with_trailing_zero_before_unit(self, en):
        assert en.normalize("3.50 km") == "three point five zero kilometers"


class TestEnglishCurrency:
    def test_single_digit_cents_means_tens_of_cents(self, en):
        # €1.5 is one euro fifty, not one euro five.
        assert (
            en.normalize("It costs €1.5 now.")
            == "It costs one euro and fifty cents now."
        )

    def test_two_digit_cents_regression_guard(self, en):
        # This case is CORRECT today and must stay correct after the refactor.
        assert en.normalize("€1.05") == "one euro and five cents"


class TestEnglishDatePhrasing:
    def test_dot_date_starts_with_article(self, en):
        # Text dates ("25 December 2023") already produce
        # "the twenty fifth of December ..."; numeric dot-dates must use the
        # same phrasing. (Hyphens are split by the TTSCleanupHandler's
        # dash-removal rule, so the expectation contains no hyphens.)
        assert (
            en.normalize("25.12.2023")
            == "the twenty fifth of December two thousand and twenty three"
        )


class TestGermanDecimals:
    def test_decimal_with_leading_zero_digit(self, de):
        assert de.normalize("3,05") == "drei Komma null fünf"

    def test_long_decimal_read_digit_by_digit(self, de):
        assert (
            de.normalize("Pi ist 3,14159.")
            == "Pi ist drei Komma eins vier eins fünf neun."
        )

    def test_decimal_with_trailing_zero_before_unit(self, de):
        assert de.normalize("3,50 km") == "drei Komma fünf null Kilometer"


class TestFrenchDecimals:
    def test_decimal_with_leading_zero_digit(self, fr):
        assert fr.normalize("3,05") == "trois virgule zéro cinq"

    def test_long_decimal_read_digit_by_digit(self, fr):
        assert (
            fr.normalize("Pi vaut 3,14159.")
            == "Pi vaut trois virgule un quatre un cinq neuf."
        )

    def test_decimal_with_trailing_zero_before_unit(self, fr):
        assert fr.normalize("3,50 km") == "trois virgule cinq zéro kilomètres"
