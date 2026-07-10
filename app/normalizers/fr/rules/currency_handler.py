import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import FrenchBaseHandler


class FrenchCurrencyHandler(FrenchBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, $11.230,00, 1.234,56€, or 500 EUR.

    French currency arrays carry two extra entries:
    ``[major_sing, major_pl, minor_sing, minor_pl, major_gender, minor_gender]``.
    The genders drive feminine agreement of "un" in the spelled-out amount
    ("vingt et une livres sterling").
    """

    conjunction = "et"

    # Extended over the common default with the HRK/HUF/INR suffix codes and
    # the "Ft" suffix, all of which the French currency data supports.
    # Thousands groups may also be separated by a space or NBSP — the French
    # convention ("35 000 €", "1 234,56 EUR"); ``_parse_amount`` strips them.
    pattern = re.compile(
        "(?P<prefix_symbol>€|\\$|£|¥|₹|₿)[ \\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[\u00A0 .,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)\b"
        "|"
        r"(?P<suffix_amount>\d{1,3}(?:[\u00A0 .,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)"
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

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        gender = names[4] if len(names) > 4 else "m"
        amount_text = self._adjust_gender(self._to_cardinal(value), gender)
        name = self._select_major_name(value, names)
        if re.search(r"(?:millions?|milliards?)$", amount_text):
            # "million"/"milliard" are nouns and take "de":
            # "trois millions d'euros", "deux milliards de dollars".
            if name[:1].lower() in "aeiouyàâéèêëïîôùûüœ":
                return f"{amount_text} d'{name}"
            return f"{amount_text} de {name}"
        return f"{amount_text} {name}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        gender = names[5] if len(names) > 5 else "m"
        amount_text = self._adjust_gender(self._to_cardinal(value), gender)
        return f"{amount_text} {self._select_minor_name(value, names)}"
