import logging
import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import HungarianBaseHandler

logger = logging.getLogger(__name__)

# Amount shapes accepted next to a currency marker. Thousands groups may be
# separated by a space or NBSP as well as by "." — the Hungarian price
# convention ("35 000 Ft", "1 000 €"), mirroring ``space_grouped_thousands``
# on HungarianBaseHandler; ``_parse_amount`` strips the separators. Without
# it only the trailing group matched ("35 000 Ft" -> "harmincöt nulla
# forint"). Decimals stay capped at 2 digits: here they are fillér/cents.
_AMOUNT = (
    r"\d{1,3}(?:[ \u00A0.,]\d{3})*(?:[.,]\d{1,2})?"
    r"|\d+(?:[.,]\d{1,2})?"
)


class HungarianCurrencyHandler(HungarianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, $11.230,00, 1.234,56€,
    500 EUR, or 3.900 Ft.

    Amounts directly before the currency noun use the attributive numeral
    form ("huszonkét euró", not "huszonkettő euró")."""

    conjunction = "és"
    scale_words = ("millió", "milliárd")

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        amount_text = self._attributive(self._to_cardinal(value))
        return f"{amount_text} {self._select_major_name(value, names)}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        amount_text = self._attributive(self._to_cardinal(value))
        return f"{amount_text} {self._select_minor_name(value, names)}"

    def _replace_scale(self, match: re.Match[str]) -> str:
        """"2 millió Ft" -> "két millió forint": like the base, but the
        numeral before the scale word is attributive ("két", not "kettő")."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            number_text = self._attributive(
                self._format_decimal(*self._parse_amount(amount_str))
            )
            return f"{number_text} {scale} {names[1]}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    # Extended over the common default with the HRK/HUF/INR suffix codes and
    # the "Ft" suffix (Hungarian forint).
    pattern = re.compile(
        "(?P<prefix_symbol>€|\\$|£|¥|₹|₿)[ \\s]*"
        rf"(?P<prefix_amount>{_AMOUNT})\b"
        "|"
        # The (?<!\d…) guards keep the scan LINEAR: without the digit-space
        # one, every group of a long "123 123 …" run is a fresh match attempt
        # that backtracks over the whole run (quadratic).
        r"(?<!\d)(?<!\d[.,])(?<!\d[ \u00A0])"
        rf"(?P<suffix_amount>{_AMOUNT})"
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
