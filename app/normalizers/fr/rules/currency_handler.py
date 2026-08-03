import logging
import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import FrenchBaseHandler

logger = logging.getLogger(__name__)


class FrenchCurrencyHandler(FrenchBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, $11.230,00, 1.234,56€, or 500 EUR.

    French currency arrays carry two extra entries:
    ``[major_sing, major_pl, minor_sing, minor_pl, major_gender, minor_gender]``.
    The genders drive feminine agreement of "un" in the spelled-out amount
    ("vingt et une livres sterling").
    """

    conjunction = "et"

    #: "million(s)"/"milliard(s)" between amount and currency marker:
    #: "1,5 million €" -> "un virgule cinq million d'euros".
    scale_words = ("million", "millions", "milliard", "milliards")

    # Extended over the common default with the HRK/HUF/INR suffix codes and
    # the "Ft" suffix, all of which the French currency data supports.
    # Thousands groups may also be separated by a space or NBSP — the French
    # convention ("35 000 €", "1 234,56 EUR"); ``_parse_amount`` strips them.
    pattern = re.compile(
        "(?P<prefix_symbol>€|\\$|£|¥|₹|₿)[ \\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[\u00A0 .,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)\b"
        "|"
        r"(?<!\d)(?<!\d[.,])(?<!\d[ \u00A0])"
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

    def _replace_scale(self, match: re.Match[str]) -> str:
        """Like the shared version, but "million"/"milliard" are French
        nouns and take "de" before the currency name: "1,5 million €" ->
        "un virgule cinq million d'euros", not "... million euros"."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            number_text = self._format_decimal(*self._parse_amount(amount_str))
            return f"{number_text} {scale} {self._elide_de(names[1])}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        gender = names[4] if len(names) > 4 else "m"
        amount_text = self._adjust_gender(self._to_cardinal(value), gender)
        name = self._select_major_name(value, names)
        if re.search(r"(?:millions?|milliards?)$", amount_text):
            # "million"/"milliard" are nouns and take "de":
            # "trois millions d'euros", "deux milliards de dollars".
            return f"{amount_text} {self._elide_de(name)}"
        return f"{amount_text} {name}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        gender = names[5] if len(names) > 5 else "m"
        amount_text = self._adjust_gender(self._to_cardinal(value), gender)
        return f"{amount_text} {self._select_minor_name(value, names)}"
