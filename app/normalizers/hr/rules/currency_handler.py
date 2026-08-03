import logging
import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import CroatianBaseHandler

logger = logging.getLogger(__name__)

# Amount shapes accepted next to a currency marker. Thousands groups may be
# separated by a space or NBSP as well as by "." — the Croatian convention
# ("1 000 €", "35 000 EUR"), mirroring ``space_grouped_thousands`` on
# CroatianBaseHandler; ``_parse_amount`` strips the separators. Without it
# only the trailing group matched ("35 000 EUR" -> "trideset pet nula eura").
# Decimals stay capped at 2 digits: here they are cents.
_AMOUNT = (
    r"\d{1,3}(?:[ \u00A0.,]\d{3})*(?:[.,]\d{1,2})?"
    r"|\d+(?:[.,]\d{1,2})?"
)


class CroatianCurrencyHandler(CroatianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, 1.234,56€, 11.230 €, or 500 HRK.

    Extends the common pattern/symbol map with the regionally relevant HRK,
    HUF, INR, RSD and Ft codes. Name selection uses the Croatian numeral
    form rule (1 / 2-4 / 5+, with the 11-14 exception): slots [0]-[3] of the
    data array hold the singular and paucal forms, optional slots [4]/[5]
    hold the genitive plural where it differs from the paucal ("dvije kune"
    vs "pet kuna"). Feminine unit names (singular ends in "a": kuna, funta,
    rupija, lipa) get gendered numerals ("jedna kuna", "dvije kune").
    """

    conjunction = "i"

    #: "milijuna"/"milijardi" between amount and currency marker:
    #: "1,5 milijuna €" -> "jedan zarez pet milijuna eura".
    scale_words = ("milijun", "milijuna", "milijardu", "milijarde", "milijardi")

    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[ \s]*"
        rf"(?P<prefix_amount>{_AMOUNT})\b"
        r"|"
        # The (?<!\d…) guards keep the scan LINEAR: without the digit-space
        # one, every group of a long "123 123 …" run is a fresh match attempt
        # that backtracks over the whole run (quadratic).
        r"(?<!\d)(?<!\d[.,])(?<!\d[ \u00A0])"
        rf"(?P<suffix_amount>{_AMOUNT})[ \s]*"
        r"(?P<suffix_code>HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b|BTC\b|RSD\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "HRK": "HRK", "HUF": "HUF", "EUR": "EUR", "USD": "USD",
        "GBP": "GBP", "JPY": "JPY", "INR": "INR", "CHF": "CHF", "BTC": "BTC",
        "Ft": "HUF",
    }

    def _replace_scale(self, match: re.Match[str]) -> str:
        """Like the shared version, but with feminine agreement before the
        "milijard-" scale words: a whole amount ending in 1 or 2 is read as
        "jednu milijardu"/"dvije milijarde", not "jedan milijardu"/"dva
        milijarde". "milijun" is masculine, so the shared "dva milijuna"
        shape is already correct and stays untouched."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            whole, decimal_digits = self._parse_amount(amount_str)
            number_text = self._format_decimal(whole, decimal_digits)
            if not decimal_digits and scale.startswith("milijard"):
                one = "jednu" if scale == "milijardu" else "jedna"
                number_text = re.sub(r"\bjedan$", one, number_text)
                number_text = re.sub(r"\bdva$", "dvije", number_text)
            # After milijuna/milijardi the unit is always genitive plural.
            plural_name = names[4] if len(names) > 4 else names[1]
            return f"{number_text} {scale} {plural_name}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    def _select_major_name(self, value: int, names: Sequence[str]) -> str:
        form = self._hr_numeral_form(value)
        if form == 0:
            return names[0]
        if form == 2 and len(names) > 4:
            return names[4]  # genitive plural differs from the paucal
        return names[1]

    def _select_minor_name(self, value: int, names: Sequence[str]) -> str:
        form = self._hr_numeral_form(value)
        if form == 0:
            return names[2]
        if form == 2 and len(names) > 5:
            return names[5]  # genitive plural differs from the paucal
        return names[3]

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        text = self._to_cardinal(value)
        if names[0].endswith("a"):
            # Feminine unit (kuna/funta/rupija): "jedna kuna", "dvije kune".
            text = re.sub(r'\bjedan\b', 'jedna', text)
            text = re.sub(r'\bdva\b', 'dvije', text)
        return f"{text} {self._select_major_name(value, names)}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        text = self._to_cardinal(value)
        if names[2].endswith("a"):
            # Feminine unit (lipa/para): "jedna lipa", "dvije pare".
            text = re.sub(r'\bjedan\b', 'jedna', text)
            text = re.sub(r'\bdva\b', 'dvije', text)
        return f"{text} {self._select_minor_name(value, names)}"
