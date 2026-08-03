import logging
import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import SerbianBaseHandler

logger = logging.getLogger(__name__)

# Amount shapes accepted next to a currency marker. Thousands groups may be
# separated by a space or NBSP as well as by "." — the Serbian convention
# ("1 000 €", "35 000 RSD"), mirroring ``space_grouped_thousands`` on
# SerbianBaseHandler; ``_parse_amount`` strips the separators. Without it
# only the trailing group matched ("1 000 €" -> "jedan nula evra").
# Decimals stay capped at 2 digits: here they are cents.
_AMOUNT = (
    r"\d{1,3}(?:[ \u00A0.,]\d{3})*(?:[.,]\d{1,2})?"
    r"|\d+(?:[.,]\d{1,2})?"
)


class SerbianCurrencyHandler(SerbianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, 1.234,56€, 11.230 €, or 500 RSD.

    Extends the common pattern/symbol map with the regionally relevant
    HRK, HUF, INR and Ft codes, and overrides the name-selection hooks with
    the Serbian plural rule (singular for numbers ending in 1, except 11).
    """

    conjunction = "i"

    #: "miliona"/"milijardi" between amount and currency marker:
    #: "2,5 miliona €" -> "dva zarez pet miliona evra".
    scale_words = ("milion", "miliona", "milijardu", "milijarde", "milijardi")

    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[ \s]*"
        rf"(?P<prefix_amount>{_AMOUNT})\b"
        r"|"
        # The (?<!\d…) guards keep the scan LINEAR: without the
        # digit-space one, every group of a long "123 123 …" run is a
        # fresh match attempt that backtracks over the whole run
        # (quadratic — measured ~0.9s on 12,000 chars).
        r"(?<!\d)(?<!\d[.,])(?<!\d[ \u00A0])"
        rf"(?P<suffix_amount>{_AMOUNT})[ \s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b|BTC\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "HRK": "HRK", "HUF": "HUF", "EUR": "EUR", "USD": "USD",
        "GBP": "GBP", "JPY": "JPY", "INR": "INR", "CHF": "CHF", "BTC": "BTC",
        "Ft": "HUF",
    }

    def _replace_scale(self, match: re.Match[str]) -> str:
        """Like the shared version, but with feminine agreement for the
        "milijard-" scale words: "1 milijardu $" -> "jednu milijardu
        dolara", "2 milijarde €" -> "dve milijarde evra"."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            whole, decimal_digits = self._parse_amount(amount_str)
            number_text = self._format_decimal(whole, decimal_digits)
            if not decimal_digits and scale.startswith("milijard"):
                if whole == 1:
                    number_text = "jednu"
                elif number_text.endswith("dva"):
                    number_text = number_text[:-3] + "dve"
            return f"{number_text} {scale} {names[1]}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    def _select_major_name(self, value: int, names: Sequence[str]) -> str:
        return names[0] if value % 10 == 1 and value % 100 != 11 else names[1]

    def _select_minor_name(self, value: int, names: Sequence[str]) -> str:
        return names[2] if value % 10 == 1 and value % 100 != 11 else names[3]
