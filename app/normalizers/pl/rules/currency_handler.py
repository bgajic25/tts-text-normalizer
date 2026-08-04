import logging
import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import PolishBaseHandler

logger = logging.getLogger(__name__)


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

    # Scale words recognized between an amount and its currency marker
    # ("2 miliony USD"); the output echoes the inflected form the writer
    # used. Genitive singular forms after decimal fractions ("1,5 miliona")
    # and the abbreviations "mln"/"mld" are not covered yet.
    scale_words = (
        "milion", "miliony", "milionów", "miliard", "miliardy", "miliardów",
    )

    # Extends the common pattern with HRK/HUF/INR/PLN/CAD/AUD codes, the Ft
    # symbol and space/NBSP-grouped thousands ("1 234,56").
    pattern = re.compile(
        r"(?P<prefix_symbol>[€$£¥₹₿])[ \s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[\s .,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?<!\d)(?<!\d[.,])(?<!\d[ \u00A0])"
        r"(?P<suffix_amount>\d{1,3}(?:[\s .,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)[ \s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b"
        r"|BTC\b|PLN\b|CAD\b|AUD\b|Ft\b|zł\b|[€$£¥₹₿])"
    )

    symbol_map = {
        **BaseCurrencyHandler.symbol_map,
        "HRK": "HRK",
        "HUF": "HUF",
        "PLN": "PLN",
        "Ft": "HUF",
        # "zł" is how Polish text actually writes its own currency; the \b
        # in the pattern keeps it out of the spelled-out "złoty"/"złotych"
        # and the unrelated word "zła".
        "zł": "PLN",
    }

    def _replace_scale(self, match: re.Match[str]) -> str:
        """"2 miliony USD" -> "dwa miliony dolarów".

        Overrides the shared shape: after "milion"/"miliard" the currency
        noun is ALWAYS genitive plural ("dwa miliony dolarów"), never the
        nominative plural the base class picks ("dwa miliony dolary")."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            number_text = self._format_decimal(*self._parse_amount(amount_str))
            return f"{number_text} {scale} {names[2]}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    def _select_major_name(self, value: int, names: Sequence[str]) -> str:
        return names[self._pl_numeral_form(value) - 1]

    def _select_minor_name(self, value: int, names: Sequence[str]) -> str:
        return names[self._pl_numeral_form(value) + 2]
