import re

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import ItalianBaseHandler


class ItalianCurrencyHandler(ItalianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, $11.230,00, 1.234,56€, or 500 EUR."""

    conjunction = "e"

    # Extended over the common default with the HRK/HUF/INR suffix codes and
    # the "Ft" suffix, all of which the Italian currency data supports.
    pattern = re.compile(
        "(?P<prefix_symbol>€|\\$|£|¥|₹|₿)[ \\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        "|"
        r"(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
        "[ \\s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b"
        r"|BTC\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "HRK": "HRK", "HUF": "HUF", "EUR": "EUR", "USD": "USD",
        "GBP": "GBP", "JPY": "JPY", "INR": "INR", "CHF": "CHF", "BTC": "BTC",
        "Ft": "HUF",
    }
