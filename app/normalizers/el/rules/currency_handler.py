import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import GreekBaseHandler


class GreekCurrencyHandler(GreekBaseHandler, BaseCurrencyHandler):
    """
    Normalizes currency formats like €1.234,56, $500 or 500 EUR.

    Greek ``currencies.json`` arrays carry gender information and are
    therefore LONGER than the common 4-element convention:
    ``[major_sing, major_pl, major_gender, minor_sing, minor_pl,
    minor_gender]`` — so the ``_format_major``/``_format_minor``/
    ``_format_zero`` hooks are overridden to index the 6-element arrays
    and apply gender agreement to the numeral itself.
    """

    conjunction = "και"

    #: "€1,5 εκατομμύρια" -> "ένα κόμμα πέντε εκατομμύρια ευρώ": the shared
    #: "number scale major-plural" shape is grammatical Greek as-is (both
    #: scale nouns are neuter, matching the default numeral gender), so
    #: ``_replace_scale`` needs no override.
    scale_words = ("εκατομμύριο", "εκατομμύρια", "δισεκατομμύριο", "δισεκατομμύρια")

    # Superset of the common pattern: also accepts HRK, HUF, INR and Ft
    # suffix codes (kept from the pre-migration Greek handler).
    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[\u00A0\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?<!\d)(?<!\d[.,])(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
        r"[\u00A0\s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b"
        r"|BTC\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "HRK": "HRK", "HUF": "HUF", "EUR": "EUR", "USD": "USD",
        "GBP": "GBP", "JPY": "JPY", "INR": "INR", "CHF": "CHF", "BTC": "BTC",
        "Ft": "HUF",
    }

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        # names[2] is the grammatical gender of the major unit.
        numeral = self._to_cardinal(value, names[2])
        return f"{numeral} {names[0] if value == 1 else names[1]}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        # names[5] is the grammatical gender of the minor unit.
        numeral = self._to_cardinal(value, names[5])
        return f"{numeral} {names[3] if value == 1 else names[4]}"

    def _format_zero(self, names: Sequence[str]) -> str:
        return f"{self._to_cardinal(0)} {names[1]}"
