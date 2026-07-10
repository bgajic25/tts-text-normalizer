import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import RussianBaseHandler


class CurrencyHandler(RussianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, 1 234,56 ₽-style spaced
    amounts, or 500 RSD.

    Extends the common pattern with space/NBSP-grouped thousands and the
    regionally relevant HRK, HUF, INR, RSD and Ft codes. ``currencies.json``
    arrays hold 6 forms: [major x3, minor x3] selected via the Russian
    numeral agreement rule (``_ru_numeral_form``).
    """

    conjunction = "и"

    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[ \s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[\s .,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?P<suffix_amount>\d{1,3}(?:[\s .,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)[ \s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b|BTC\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "HRK": "HRK", "HUF": "HUF", "EUR": "EUR", "USD": "USD",
        "GBP": "GBP", "JPY": "JPY", "INR": "INR", "CHF": "CHF", "BTC": "BTC",
        "Ft": "HUF",
    }

    def _select_major_name(self, value: int, names: Sequence[str]) -> str:
        return names[self._ru_numeral_form(value) - 1]

    def _select_minor_name(self, value: int, names: Sequence[str]) -> str:
        return names[self._ru_numeral_form(value) + 2]
