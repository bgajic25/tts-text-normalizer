"""Greek base handler — thin subclass of the shared common core.

num2words has NO Greek support, so this module keeps the custom
gender-aware Greek cardinal converter (``_greek_cardinal``) and overrides
``_to_cardinal`` so every shared helper (``_format_decimal``,
``_spell_digits``, the common number/measurement/currency handlers) routes
through it.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import GreekBaseHandler, safe_replacement``.
"""
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["GreekBaseHandler", "safe_replacement", "_greek_cardinal"]

_UNITS: dict[int, str | dict[str, str]] = {
    0: "μηδέν",
    1: {"m": "ένας", "f": "μία", "n": "ένα"},
    2: "δύο",
    3: {"m": "τρεις", "f": "τρεις", "n": "τρία"},
    4: {"m": "τέσσερις", "f": "τέσσερις", "n": "τέσσερα"},
    5: "πέντε", 6: "έξι", 7: "επτά", 8: "οκτώ", 9: "εννέα",
}

_TEENS: dict[int, str | dict[str, str]] = {
    10: "δέκα", 11: "έντεκα", 12: "δώδεκα",
    13: {"m": "δεκατρείς", "f": "δεκατρείς", "n": "δεκατρία"},
    14: {"m": "δεκατέσσερις", "f": "δεκατέσσερις", "n": "δεκατέσσερα"},
    15: "δεκαπέντε", 16: "δεκαέξι", 17: "δεκαεπτά", 18: "δεκαοκτώ", 19: "δεκαεννέα",
}

_TENS = {
    2: "είκοσι", 3: "τριάντα", 4: "σαράντα", 5: "πενήντα",
    6: "εξήντα", 7: "εβδομήντα", 8: "ογδόντα", 9: "ενενήντα",
}

_HUNDREDS_STEMS = {
    2: "διακόσ", 3: "τριακόσ", 4: "τετρακόσ", 5: "πεντακόσ",
    6: "εξακόσ", 7: "επτακόσ", 8: "οκτακόσ", 9: "εννιακόσ",
}
_HUNDREDS_SUFFIX = {"m": "ιοι", "f": "ιες", "n": "ια"}

# "One thousand" is an adjective in Greek and agrees with the counted noun:
# 1300 λίρες (f) -> "χίλιες τριακόσιες", 1300 ίπποι (m) -> "χίλιοι τριακόσιοι".
_THOUSAND = {"m": "χίλιοι", "f": "χίλιες", "n": "χίλια"}


def _greek_cardinal(n: int, gender: str = "n") -> str:
    """Convert integer to Greek cardinal words with gender agreement."""
    if n == 0:
        return "μηδέν"
    if n < 0:
        return "μείον " + _greek_cardinal(-n, gender)

    parts = []

    # Millions
    if n >= 1_000_000:
        millions = n // 1_000_000
        n %= 1_000_000
        if millions == 1:
            parts.append("ένα εκατομμύριο")
        else:
            parts.append(f"{_greek_cardinal(millions, 'n')} εκατομμύρια")

    # Thousands
    if n >= 1000:
        thousands = n // 1000
        n %= 1000
        if thousands == 1:
            parts.append(_THOUSAND[gender])
        else:
            # χιλιάδες is feminine, so preceding number takes feminine gender
            parts.append(f"{_greek_cardinal(thousands, 'f')} χιλιάδες")

    # Hundreds
    if n >= 100:
        hundreds = n // 100
        n %= 100
        if hundreds == 1:
            # "εκατό" (100) takes a linking "ν" -> "εκατόν" when more digits
            # follow (101 = "εκατόν ένα", 150 = "εκατόν πενήντα"); the bare
            # form is used only when 100 is the whole value.
            parts.append("εκατόν" if n > 0 else "εκατό")
        else:
            stem = _HUNDREDS_STEMS[hundreds]
            suffix = _HUNDREDS_SUFFIX[gender]
            parts.append(stem + suffix)

    # Tens and units
    if 10 <= n <= 19:
        entry = _TEENS[n]
        if isinstance(entry, dict):
            parts.append(entry[gender])
        else:
            parts.append(entry)
    elif n >= 20:
        tens = n // 10
        ones = n % 10
        tens_word = _TENS[tens]
        if ones == 0:
            parts.append(tens_word)
        else:
            unit_entry = _UNITS[ones]
            if isinstance(unit_entry, dict):
                parts.append(f"{tens_word} {unit_entry[gender]}")
            else:
                parts.append(f"{tens_word} {unit_entry}")
    elif 1 <= n <= 9:
        entry = _UNITS[n]
        if isinstance(entry, dict):
            parts.append(entry[gender])
        else:
            parts.append(entry)

    return " ".join(parts)


class GreekBaseHandler(LanguageBaseHandler):
    """
    Base class for all Greek normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "el"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "κόμμα"

    def _to_cardinal(self, n: int, gender: str = "n") -> str:
        """Greek cardinal with gender agreement (custom — no num2words).

        The extra ``gender`` kwarg has a default so every common-base call
        site (``_to_cardinal(n)``) stays compatible."""
        return _greek_cardinal(n, gender)
