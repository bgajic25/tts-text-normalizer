"""Unit tests for LanguageBaseHandler._parse_amount.

The parser returns (whole: int, decimal_digits: str) — the decimal part is a
STRING of digits so callers can read it digit-by-digit or as cents.
"""
import pytest

from app.normalizers.common.base_handler import LanguageBaseHandler


@pytest.fixture(scope="module")
def handler():
    return LanguageBaseHandler()


# --- no separator ---------------------------------------------------------

@pytest.mark.parametrize(("raw", "expected"), [
    ("0", (0, "")),
    ("7", (7, "")),
    ("1234", (1234, "")),
])
def test_no_separator(handler, raw, expected):
    assert handler._parse_amount(raw) == expected


# --- both separators: rightmost is the decimal separator ------------------

@pytest.mark.parametrize(("raw", "expected"), [
    ("1.234,56", (1234, "56")),      # German style
    ("1,234.56", (1234, "56")),      # US style
    ("1.234.567,89", (1234567, "89")),
    ("1,234,567.89", (1234567, "89")),
    ("1,234.5", (1234, "5")),
    ("1.234,5678", (1234, "5678")),
])
def test_both_separators_rightmost_is_decimal(handler, raw, expected):
    assert handler._parse_amount(raw) == expected


# --- one separator type, multiple occurrences: grouping -------------------

@pytest.mark.parametrize(("raw", "expected"), [
    ("1.234.567", (1234567, "")),
    ("1,234,567", (1234567, "")),
])
def test_single_type_multiple_occurrences_is_grouping(handler, raw, expected):
    assert handler._parse_amount(raw) == expected


# --- one separator, single occurrence, exactly 3 digits: grouping ---------

@pytest.mark.parametrize(("raw", "expected"), [
    ("1.234", (1234, "")),
    ("1,234", (1234, "")),
    ("11.000", (11000, "")),
])
def test_single_separator_three_digits_is_grouping(handler, raw, expected):
    assert handler._parse_amount(raw) == expected


def test_zero_whole_part_with_three_digits_is_decimal(handler):
    # "0.234" cannot be a thousands-grouped integer.
    assert handler._parse_amount("0.234") == (0, "234")


# --- one separator, single occurrence, 1-2 digits: decimal ----------------

@pytest.mark.parametrize(("raw", "expected"), [
    ("3.5", (3, "5")),
    ("3,5", (3, "5")),
    ("3.05", (3, "05")),
    ("3,05", (3, "05")),
    ("3.50", (3, "50")),
    ("1.5", (1, "5")),
])
def test_single_separator_one_or_two_digits_is_decimal(handler, raw, expected):
    assert handler._parse_amount(raw) == expected


# --- one separator, single occurrence, >3 digits: DECIMAL (bugfix) --------

@pytest.mark.parametrize(("raw", "expected"), [
    ("3.14159", (3, "14159")),
    ("3,14159", (3, "14159")),
    ("2.7182", (2, "7182")),
])
def test_single_separator_more_than_three_digits_is_decimal(handler, raw, expected):
    # Previously "3.14159" was misread as the integer 314159.
    assert handler._parse_amount(raw) == expected


# --- trailing separator ----------------------------------------------------

@pytest.mark.parametrize(("raw", "expected"), [
    ("123.", (123, "")),
    ("123,", (123, "")),
])
def test_trailing_separator(handler, raw, expected):
    assert handler._parse_amount(raw) == expected


# --- spaces and NBSP are stripped first ------------------------------------

@pytest.mark.parametrize(("raw", "expected"), [
    ("1 234", (1234, "")),
    ("1\u00A0234,56", (1234, "56")),  # non-breaking-space grouping
    ("  42  ", (42, "")),
])
def test_spaces_and_nbsp_stripped(handler, raw, expected):
    assert handler._parse_amount(raw) == expected


# --- unparseable: raises ValueError ----------------------------------------
# Callers are always inside @safe_replacement, which catches the error and
# keeps the original token verbatim. (Previously this returned (0, ""),
# which made the pipeline replace unparseable tokens with the word "zero".)

@pytest.mark.parametrize("raw", [
    "", None, "abc", "1.2.3,4x", "12x34", "--", ".",
])
def test_unparseable_raises_value_error(handler, raw):
    with pytest.raises(ValueError):
        handler._parse_amount(raw)
