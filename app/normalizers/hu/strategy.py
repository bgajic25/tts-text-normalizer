import re

from app.normalizers.base import ChainNormalizerStrategy, NormalizationHandler
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import HungarianCurrencyHandler
from .rules.date_handler import HungarianDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import HungarianMeasurementHandler
from .rules.multiplication_handler import HungarianMultiplicationHandler
from .rules.number_handler import HungarianNumberHandler
from .rules.range_handler import HungarianRangeHandler
from .rules.sign_handler import HungarianSignHandler


class HungarianSuffixHandler(NormalizationHandler):
    """Removes hyphens before Hungarian case suffixes and lengthens a final
    a/e → á/é ("kétezer-huszonhárom-ban" → "kétezer-huszonháromban").

    MUST run BEFORE TTSCleanupHandler: its dash rule would otherwise split
    "-ban"/"-én"/... off as separate words.
    """

    _SUFFIXES = (
        r"ba|be|ban|ben|ra|re|on|en|én|ön|ból|ből|ról|ről|tól|től"
        r"|nak|nek|hoz|hez|höz|ig|kor|val|vel|kal|kel|ért|nál|nél"
    )
    # (?<!\w) pins the match to a token START. Without it the engine
    # retries from every position inside a long word-character run,
    # and each attempt backtracks the whole run hunting for the
    # hyphen — quadratic (measured: 16 s for 40 kB, 1.7 s at the
    # API's own 10,000-character cap; ~10 ms in every other language).
    _suffix_pattern = re.compile(rf"(?<!\w)(\w+)-({_SUFFIXES})\b")

    def _apply(self, text: str) -> str:
        def _fix(m: re.Match[str]) -> str:
            word = m.group(1)
            suffix = m.group(2)
            if word.endswith("a"):
                word = word[:-1] + "á"
            elif word.endswith("e"):
                word = word[:-1] + "é"
            return word + suffix

        return self._suffix_pattern.sub(_fix, text)


class HungarianNormalizerStrategy(ChainNormalizerStrategy):
    """Hungarian normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        HungarianRangeHandler,          # "0-100" -> "nullától százig" before numbers
        HungarianSignHandler,           # after ranges: a range dash is never a sign
        HungarianDateHandler,           # before numbers break dates
        HungarianCurrencyHandler,
        HungarianMultiplicationHandler,  # × before generic numbers
        HungarianMeasurementHandler,
        HungarianNumberHandler,         # generic numbers last of the value handlers
        DictionaryHandler,
        HungarianSuffixHandler,         # join case suffixes before dash cleanup
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
