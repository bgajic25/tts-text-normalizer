import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import SpanishBaseHandler


class SpanishCurrencyHandler(SpanishBaseHandler, BaseCurrencyHandler):
    """
    Normalizes currency formats like €1.234,56, 1.234,56€ or 500 EUR.

    Uses "con" to connect major and minor currency units, the standard
    convention in Spanish financial and spoken language.

    currencies.json entries are
    ``[major_sing, major_pl, minor_sing, minor_pl, gender_major,
    gender_minor]``; the numeral is gender-adjusted to agree with the unit
    name ("una libra", "veintiún dólares").
    """

    conjunction = "con"

    # Extends the common pattern with HRK/HUF/INR codes and the Ft symbol.
    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[ \s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
        r"[ \s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b"
        r"|BTC\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        **BaseCurrencyHandler.symbol_map,
        "HRK": "HRK",
        "HUF": "HUF",
        "Ft": "HUF",
    }

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        gender = names[4] if len(names) > 4 else "m"
        amount_text = self._adjust_gender(self._to_cardinal(value), gender)
        return f"{amount_text} {self._select_major_name(value, names)}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        gender = names[5] if len(names) > 5 else "m"
        amount_text = self._adjust_gender(self._to_cardinal(value), gender)
        return f"{amount_text} {self._select_minor_name(value, names)}"
