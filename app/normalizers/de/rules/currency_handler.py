import logging
import re

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import GermanBaseHandler

logger = logging.getLogger(__name__)


class GermanCurrencyHandler(GermanBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, $11.230,00, 1.234,56€, or 500 EUR."""

    conjunction = "und"

    #: "Millionen"/"Milliarden" between amount and currency marker:
    #: "€1,5 Millionen" -> "eins Komma fünf Millionen Euro".
    #: The abbreviations "Mio."/"Mrd." (with the dotless headline variants)
    #: are the dominant spelling in financial text; they are expanded to the
    #: spoken form via ``scale_abbreviations`` below. "Bio." (Billionen) is
    #: deliberately absent: "Bio" is a common free-standing word in German.
    scale_words = (
        "Million", "Millionen", "Milliarde", "Milliarden",
        "Billion", "Billionen",
        "Mio.", "Mio", "Mrd.", "Mrd",
    )

    #: Abbreviation -> (singular, plural) spoken form. A matched spelled-out
    #: scale word is echoed as written; an abbreviation must be expanded or
    #: the raw "Mrd." would reach the TTS engine. When "Mrd." ends a
    #: sentence, its dot serves as the sentence period (§ Duden) and is
    #: consumed with the match — the mid-sentence reading is the common case
    #: and a kept dot there would be a false sentence break.
    scale_abbreviations: dict[str, tuple[str, str]] = {
        "Mio.": ("Million", "Millionen"),
        "Mio": ("Million", "Millionen"),
        "Mrd.": ("Milliarde", "Milliarden"),
        "Mrd": ("Milliarde", "Milliarden"),
    }

    # Extended over the common default with the HRK/HUF/INR suffix codes and
    # the "Ft" suffix, all of which the German currency data supports.
    pattern = re.compile(
        "(?P<prefix_symbol>€|\\$|£|¥|₹|₿)[ \\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        "|"
        r"(?<!\d)(?<!\d[.,])(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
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

    def _replace_scale(self, match: re.Match[str]) -> str:
        """Like the shared version, but an amount of exactly 1 is read with
        the feminine "eine" (Million/Milliarde are feminine): "€1 Million"
        -> "eine Million Euro", not "eins Million Euro"."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            whole, decimal_digits = self._parse_amount(amount_str)
            singular = whole == 1 and not decimal_digits
            if singular:
                number_text = "eine"
            else:
                number_text = self._format_decimal(whole, decimal_digits)
            if scale in self.scale_abbreviations:
                scale = self.scale_abbreviations[scale][0 if singular else 1]
            return f"{number_text} {scale} {names[1]}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)
