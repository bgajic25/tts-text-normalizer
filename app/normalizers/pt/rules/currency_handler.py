import logging
import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import PortugueseBaseHandler

logger = logging.getLogger(__name__)


class PortugueseCurrencyHandler(PortugueseBaseHandler, BaseCurrencyHandler):
    """
    Normalizes currency formats like €1.234,56, 1.234,56€ or 500 EUR.

    currencies.json entries are
    ``[major_sing, major_pl, minor_sing, minor_pl, gender_major,
    gender_minor]``; the numeral is gender-adjusted to agree with the unit
    name ("uma libra esterlina").
    """

    conjunction = "e"

    #: Scale words RECOGNIZED between an amount and its currency marker.
    #: European Portuguese is what the normalizer WRITES (num2words "pt"
    #: agrees: 10^9 is "mil milhões", "bilião" is 10^12) — but recognition
    #: must also cover the Brazilian short scale, because ``_replace_scale``
    #: echoes the writer's own scale word, so "3 bilhões €" reads "três
    #: bilhões de euros": the author's variety is preserved and the symbol
    #: is verbalized. Recognizing only the European forms left the whole
    #: amount unmatched (the plain currency pattern's separator cannot span
    #: letters), so the raw "€" survived into the output — an unreadable
    #: glyph for a TTS engine.
    #: Listed longest-first so the alternation prefers "mil milhões" over
    #: bare "milhões". "€1,5 milhões" -> "um vírgula cinco milhões de euros".
    scale_words = (
        # European Portuguese (canonical for generated output).
        "mil milhões", "milhões", "milhão", "biliões", "bilião",
        "triliões", "trilião",
        # Brazilian short scale (recognized only, echoed as written).
        "bilhões", "bilhão", "trilhões", "trilhão",
    )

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

    def __init__(self) -> None:
        super().__init__()
        # Last-resort net so a currency GLYPH can NEVER reach the TTS
        # engine: whatever the amount passes did not claim ("mil milhões de
        # €", a bare "preço em €", a scale word nobody listed) is spoken as
        # the plural unit name. Letter codes ("EUR") are left alone — they
        # are at least pronounceable, and "500 EUR" is already handled.
        glyphs = sorted(
            (s for s in self._symbol_map if not s.isalnum()),
            key=len,
            reverse=True,
        )
        self._glyph_chars = frozenset("".join(glyphs))
        self._stray_symbol: re.Pattern[str] | None = (
            re.compile("|".join(re.escape(g) for g in glyphs)) if glyphs else None
        )

    def _apply(self, text: str) -> str:
        # super() runs the scale pass and then the amount pass; only what
        # both left behind is swept.
        text = super()._apply(text)
        if self._stray_symbol is not None:
            text = self._stray_symbol.sub(self._replace_stray, text)
        return text

    def _replace_stray(self, match: re.Match[str]) -> str:
        """A leftover glyph -> plural unit name ("em €" -> "em euros").

        Spacing is restored only where the glyph was glued to a word or to
        another glyph ("3 bilhões€" -> "3 bilhões euros"), so sentence
        punctuation stays tight ("muitos €." -> "muitos euros.").
        """
        try:
            names = self._currency_names[self._symbol_map[match.group(0)]]
            text, (start, end) = match.string, match.span()
            before = " " if start > 0 and self._glued(text[start - 1]) else ""
            after = " " if end < len(text) and self._glued(text[end]) else ""
            return f"{before}{names[1]}{after}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to verbalize stray currency symbol "
                f"'{match.group(0)}' using {self.__class__.__name__}. "
                f"Error: {e}."
            )
            return match.group(0)

    def _glued(self, char: str) -> bool:
        """True for a neighbour the spoken name must not run into."""
        return char.isalnum() or char in self._glyph_chars

    def _replace_scale(self, match: re.Match[str]) -> str:
        """Like the shared version, but Portuguese links the scale word to
        the unit name with "de" ("milhões de euros", never "milhões
        euros"): "€1,5 milhões" -> "um vírgula cinco milhões de euros"."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            number_text = self._format_decimal(*self._parse_amount(amount_str))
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
