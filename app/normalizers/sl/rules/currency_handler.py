import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import SlovenianBaseHandler


class SlovenianCurrencyHandler(SlovenianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, 1.234,56€, or 500 EUR.

    Extends the common pattern/symbol map with the regionally relevant HRK,
    HUF, INR, RSD and Ft codes. ``currencies.json`` arrays hold 6 forms:
    [major_singular, major_dual, major_plural, minor_singular, minor_dual,
    minor_plural] — selected with the Slovenian singular/dual/plural rule.
    """

    conjunction = "in"

    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[ \s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)[ \s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b|BTC\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "HRK": "HRK", "HUF": "HUF", "EUR": "EUR", "USD": "USD",
        "GBP": "GBP", "JPY": "JPY", "INR": "INR", "CHF": "CHF", "BTC": "BTC",
        "Ft": "HUF",
    }

    @staticmethod
    def _three_form(value: int, singular: str, dual: str, plural: str) -> str:
        """Slovenian number agreement: 1 -> singular, 2 -> dual, else plural."""
        last_two = value % 100
        if last_two == 1:
            return singular
        if last_two == 2:
            return dual
        return plural

    def _select_major_name(self, value: int, names: Sequence[str]) -> str:
        return self._three_form(value, names[0], names[1], names[2])

    def _select_minor_name(self, value: int, names: Sequence[str]) -> str:
        return self._three_form(value, names[3], names[4], names[5])
