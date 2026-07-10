import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import PolishBaseHandler


class PolishCurrencyHandler(PolishBaseHandler, BaseCurrencyHandler):
    """
    Normalizes currency formats like €1.234,56, 1 234,56 zł-style amounts
    (space-grouped thousands) or 500 PLN.

    currencies.json entries are SIX-form arrays:
    ``[major_nom_sg, major_nom_pl, major_gen_pl,
    minor_nom_sg, minor_nom_pl, minor_gen_pl]``
    selected via the Polish numeral form rule (1 / 2-4 / 5+).
    """

    conjunction = "i"

    # Extends the common pattern with HRK/HUF/INR/PLN codes, the Ft symbol
    # and space/NBSP-grouped thousands ("1 234,56").
    pattern = re.compile(
        r"(?P<prefix_symbol>[€$£¥₹₿])[ \s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[\s .,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?P<suffix_amount>\d{1,3}(?:[\s .,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)[ \s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b"
        r"|BTC\b|PLN\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        **BaseCurrencyHandler.symbol_map,
        "HRK": "HRK",
        "HUF": "HUF",
        "PLN": "PLN",
        "Ft": "HUF",
    }

    def _select_major_name(self, value: int, names: Sequence[str]) -> str:
        return names[self._pl_numeral_form(value) - 1]

    def _select_minor_name(self, value: int, names: Sequence[str]) -> str:
        return names[self._pl_numeral_form(value) + 2]
