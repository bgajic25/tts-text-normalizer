import logging
import re

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import ItalianBaseHandler

logger = logging.getLogger(__name__)


class ItalianCurrencyHandler(ItalianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, $11.230,00, 1.234,56€, or 500 EUR."""

    conjunction = "e"

    #: "€1,5 milioni" -> "uno virgola cinque milioni di euro".
    scale_words = ("milione", "milioni", "miliardo", "miliardi")

    # Extended over the common default with the HRK/HUF/INR suffix codes and
    # the "Ft" suffix, all of which the Italian currency data supports.
    pattern = re.compile(
        "(?P<prefix_symbol>€|\\$|£|¥|₹|₿)[ \\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        "|"
        r"(?<!\d)(?<!\d[.,])(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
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
        """Like the shared version, but Italian needs the partitive "di"
        between the scale word and the currency name ("tre milioni di
        euro", never "milioni euro"), and an amount of exactly 1 is read
        with the apocopated "un" ("€1 milione" -> "un milione di euro",
        not "uno milione")."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            whole, decimal_digits = self._parse_amount(amount_str)
            if whole == 1 and not decimal_digits:
                number_text = "un"
            else:
                number_text = self._format_decimal(whole, decimal_digits)
            return f"{number_text} {scale} di {names[1]}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)
