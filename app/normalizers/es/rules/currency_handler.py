import logging
import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import SpanishBaseHandler

logger = logging.getLogger(__name__)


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
    scale_words = ("millón", "millones")

    # Extends the common pattern with HRK/HUF/INR/CAD/AUD codes and the Ft
    # symbol.
    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[ \s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?<!\d)(?<!\d[.,])(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
        r"[ \s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|CAD\b|AUD\b|USD\b|EUR\b|GBP\b"
        r"|JPY\b|CHF\b|BTC\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        **BaseCurrencyHandler.symbol_map,
        "HRK": "HRK",
        "HUF": "HUF",
        "Ft": "HUF",
    }

    def _replace_scale(self, match: re.Match[str]) -> str:
        """"$1,5 millones" -> "uno coma cinco millones de dólares"."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            whole_val, decimal_digits = self._parse_amount(amount_str)
            number_text = self._format_decimal(whole_val, decimal_digits)
            if not decimal_digits:
                # Apocope before the masculine scale word: "un millón".
                number_text = self._adjust_gender(number_text, "m")
            # Spanish links the scale word to the unit with "de":
            # "millones de dólares", never "millones dólares".
            return f"{number_text} {scale} de {names[1]}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        gender = names[4] if len(names) > 4 else "m"
        amount_text = self._adjust_gender(self._to_cardinal(value), gender)
        return f"{amount_text} {self._select_major_name(value, names)}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        gender = names[5] if len(names) > 5 else "m"
        amount_text = self._adjust_gender(self._to_cardinal(value), gender)
        return f"{amount_text} {self._select_minor_name(value, names)}"
