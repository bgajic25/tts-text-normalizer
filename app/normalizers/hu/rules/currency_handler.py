import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import HungarianBaseHandler


class HungarianCurrencyHandler(HungarianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, $11.230,00, 1.234,56€,
    500 EUR, or 3.900 Ft.

    Amounts directly before the currency noun use the attributive numeral
    form ("huszonkét euró", not "huszonkettő euró")."""

    conjunction = "és"

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        amount_text = self._attributive(self._to_cardinal(value))
        return f"{amount_text} {self._select_major_name(value, names)}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        amount_text = self._attributive(self._to_cardinal(value))
        return f"{amount_text} {self._select_minor_name(value, names)}"

    # Extended over the common default with the HRK/HUF/INR suffix codes and
    # the "Ft" suffix (Hungarian forint).
    pattern = re.compile(
        "(?P<prefix_symbol>€|\\$|£|¥|₹|₿)[ \\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        "|"
        r"(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
        "[ \\s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b"
        r"|BTC\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "HRK": "HRK", "HUF": "HUF", "EUR": "EUR", "USD": "USD",
        "GBP": "GBP", "JPY": "JPY", "INR": "INR", "CHF": "CHF", "BTC": "BTC",
        "Ft": "HUF",
    }
