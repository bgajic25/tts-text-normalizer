"""Maltese base handler — thin subclass of the shared common core.

num2words has NO Maltese support, so this module keeps the custom
Semitic-number-system converter (``_maltese_cardinal``: dual forms,
construct-state numerals, "-il" teens) and overrides ``_to_cardinal`` so
every shared helper (``_format_decimal``, ``_spell_digits``, the common
number/measurement/currency handlers) routes through it.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import MalteseBaseHandler, safe_replacement``.
"""
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["MalteseBaseHandler", "safe_replacement", "_maltese_cardinal"]

_UNITS_STANDALONE = {
    0: "żero", 1: "wieħed", 2: "tnejn", 3: "tlieta", 4: "erbgħa",
    5: "ħamsa", 6: "sitta", 7: "sebgħa", 8: "tmienja", 9: "disgħa",
}

_TEENS = {
    11: "ħdax", 12: "tnax", 13: "tlettax", 14: "erbatax",
    15: "ħmistax", 16: "sittax", 17: "sbatax", 18: "tmintax", 19: "dsatax",
}

_TENS = {
    1: "għaxra", 2: "għoxrin", 3: "tletin", 4: "erbgħin", 5: "ħamsin",
    6: "sittin", 7: "sebgħin", 8: "tmenin", 9: "disgħin",
}

_HUNDREDS = {
    1: "mija", 2: "mitejn",
    3: "tliet mija", 4: "erba' mija", 5: "ħames mija",
    6: "sitt mija", 7: "seba' mija", 8: "tminn mija", 9: "disa' mija",
}

_THOUSANDS_CONSTRUCT = {
    3: "tlitt", 4: "erbat", 5: "ħamest", 6: "sitt",
    7: "sebat", 8: "tmint", 9: "disat", 10: "għaxart",
}


def _maltese_under_hundred(n: int) -> str:
    """Convert 1-99 to Maltese."""
    if n <= 0:
        return ""
    if n <= 9:
        return _UNITS_STANDALONE[n]
    if n == 10:
        return _TENS[1]
    if 11 <= n <= 19:
        return _TEENS[n]
    tens = n // 10
    ones = n % 10
    if ones == 0:
        return _TENS[tens]
    return f"{_UNITS_STANDALONE[ones]} u {_TENS[tens]}"


def _maltese_cardinal(n: int) -> str:
    """Convert integer to Maltese cardinal words."""
    if n == 0:
        return "żero"
    if n < 0:
        return "minus " + _maltese_cardinal(-n)

    parts = []

    # Millions
    if n >= 1_000_000:
        millions = n // 1_000_000
        n %= 1_000_000
        if millions == 1:
            parts.append("miljun")
        elif millions == 2:
            parts.append("żewġ miljuni")
        elif 3 <= millions <= 10:
            construct = _THOUSANDS_CONSTRUCT.get(
                millions, _UNITS_STANDALONE.get(millions, "")
            )
            parts.append(f"{construct} miljuni")
        else:
            parts.append(f"{_maltese_cardinal(millions)} miljun")

    # Thousands
    if n >= 1000:
        thousands = n // 1000
        n %= 1000
        if thousands == 1:
            parts.append("elf")
        elif thousands == 2:
            parts.append("elfejn")
        elif 3 <= thousands <= 10:
            construct = _THOUSANDS_CONSTRUCT.get(
                thousands, _UNITS_STANDALONE.get(thousands, "")
            )
            parts.append(f"{construct} elef")
        elif 11 <= thousands <= 19:
            teen = _TEENS.get(thousands, "")
            parts.append(f"{teen}-il elf")
        elif 20 <= thousands <= 99:
            parts.append(f"{_maltese_under_hundred(thousands)} elf")
        else:
            parts.append(f"{_maltese_cardinal(thousands)} elf")

    # Hundreds
    if n >= 100:
        hundreds = n // 100
        n %= 100
        parts.append(_HUNDREDS[hundreds])

    # Tens and units (1-99)
    if n > 0:
        parts.append(_maltese_under_hundred(n))

    return " u ".join(parts)


class MalteseBaseHandler(LanguageBaseHandler):
    """
    Base class for all Maltese normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "mt"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "virgola"

    def _to_cardinal(self, n: int) -> str:
        """Maltese cardinal (custom converter — no num2words support)."""
        return _maltese_cardinal(n)
