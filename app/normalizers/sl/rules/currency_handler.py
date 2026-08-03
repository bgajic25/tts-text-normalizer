import logging
import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import SlovenianBaseHandler

logger = logging.getLogger(__name__)

# Amount shapes accepted next to a currency marker. Thousands groups may be
# separated by a space or NBSP as well as by "." — the Slovenian convention
# ("35 000 EUR", "1 000 000 €"), mirroring ``space_grouped_thousands`` on
# SlovenianBaseHandler; ``_parse_amount`` strips the separators. Without it
# only the trailing group matched ("35 000 EUR" -> "petintrideset nič evrov"),
# while the unit-word spelling "35 000 evrov" already read correctly because
# the number handler's token honors the flag.
# Decimals stay capped at 2 digits: here they are cents.
_AMOUNT = (
    r"\d{1,3}(?:[ \u00A0.,]\d{3})*(?:[.,]\d{1,2})?"
    r"|\d+(?:[.,]\d{1,2})?"
)


class SlovenianCurrencyHandler(SlovenianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, 1.234,56€, or 500 EUR.

    Extends the common pattern/symbol map with the regionally relevant HRK,
    HUF, INR, RSD and Ft codes. ``currencies.json`` arrays hold 6 forms:
    [major_singular, major_dual, major_plural, minor_singular, minor_dual,
    minor_plural] — selected with the Slovenian singular/dual/plural rule.
    """

    conjunction = "in"

    #: "milijona"/"milijard" between amount and currency marker:
    #: "1,5 milijona €" -> "ena vejica pet milijona evrov".
    scale_words = (
        "milijon", "milijona", "milijone", "milijonov",
        "milijardo", "milijarde", "milijard",
    )

    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[ \s]*"
        rf"(?P<prefix_amount>{_AMOUNT})\b"
        r"|"
        # The (?<!\d…) guards keep the scan LINEAR: without the digit-space
        # one, every group of a long "123 123 …" run is a fresh match attempt
        # that backtracks over the whole run (quadratic).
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
        """Like the shared version, but the unit after a scale word is the
        genitive plural names[2] ("milijona evrov" — the shared names[1]
        would pick the dual "evra"), and a whole amount agrees in gender
        with the scale word: masculine "en milijon"/"dva milijona",
        feminine accusative "eno milijardo" (num2words' counting forms
        are "ena"/"dve")."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            whole, decimal_digits = self._parse_amount(amount_str)
            number_text = self._format_decimal(whole, decimal_digits)
            if not decimal_digits:
                if scale.startswith("milijon"):
                    number_text = re.sub(r"\bena$", "en", number_text)
                    number_text = re.sub(r"\bdve$", "dva", number_text)
                elif scale == "milijardo":
                    number_text = re.sub(r"\bena$", "eno", number_text)
            # After a scale word the unit is always genitive plural.
            return f"{number_text} {scale} {names[2]}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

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
