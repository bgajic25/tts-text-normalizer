import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import CroatianBaseHandler


class CurrencyHandler(CroatianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, 1.234,56€, 11.230 €, or 500 HRK.

    Extends the common pattern/symbol map with the regionally relevant HRK,
    HUF, INR, RSD and Ft codes. Name selection uses the Croatian plural rule
    (singular for numbers ending in 1, except 11); when the selected unit
    name is feminine (ends in "a", e.g. "kuna"/"lipa"), the trailing "jedan"
    of the numeral is turned into "jedna" — same as the pre-migration code.
    """

    conjunction = "i"

    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[ \s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)[ \s]*"
        r"(?P<suffix_code>HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b|BTC\b|RSD\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "HRK": "HRK", "HUF": "HUF", "EUR": "EUR", "USD": "USD",
        "GBP": "GBP", "JPY": "JPY", "INR": "INR", "CHF": "CHF", "BTC": "BTC",
        "Ft": "HUF",
    }

    def _select_major_name(self, value: int, names: Sequence[str]) -> str:
        return names[0] if value % 10 == 1 and value % 100 != 11 else names[1]

    def _select_minor_name(self, value: int, names: Sequence[str]) -> str:
        return names[2] if value % 10 == 1 and value % 100 != 11 else names[3]

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        name = self._select_major_name(value, names)
        text = self._to_cardinal(value)
        if name.endswith("a"):
            text = re.sub(r'\bjedan\b', 'jedna', text)
        return f"{text} {name}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        name = self._select_minor_name(value, names)
        text = self._to_cardinal(value)
        if name.endswith("a"):
            text = re.sub(r'\bjedan\b', 'jedna', text)
        return f"{text} {name}"
