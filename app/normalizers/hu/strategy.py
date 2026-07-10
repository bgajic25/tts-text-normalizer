import re

from app.normalizers.base import NormalizationHandler, NormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import HungarianCurrencyHandler
from .rules.date_handler import HungarianDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import HungarianMeasurementHandler
from .rules.multiplication_handler import HungarianMultiplicationHandler
from .rules.number_handler import HungarianNumberHandler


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
    _suffix_pattern = re.compile(rf"(\w+)-({_SUFFIXES})\b")

    def handle(self, text: str) -> str:
        def _fix(m: re.Match[str]) -> str:
            word = m.group(1)
            suffix = m.group(2)
            if word.endswith("a"):
                word = word[:-1] + "á"
            elif word.endswith("e"):
                word = word[:-1] + "é"
            return word + suffix

        text = self._suffix_pattern.sub(_fix, text)
        return super().handle(text)


class HungarianNormalizerStrategy(NormalizerStrategy):
    """
    The concrete strategy for normalizing Hungarian text.
    It constructs and executes a chain of normalization handlers.
    """

    def __init__(self) -> None:
        self._chain_head: NormalizationHandler = self._build_chain()

    def _build_chain(self) -> NormalizationHandler:
        """
        Build the chain of responsibility in correct order:
        1. TextPreCleanHandler - MUST BE FIRST (strips emojis and URLs)
        2. DateHandler - before numbers break dates
        3. CurrencyHandler - handle €, $, Ft, etc.
        4. MultiplicationHandler - handle × (before general numbers)
        5. MeasurementHandler - handle m², km/h, etc.
        6. NumberHandler - handle remaining numbers
        7. DictionaryHandler - handle abbreviations/acronyms
        8. HungarianSuffixHandler - join case suffixes (before dash cleanup)
        9. TTSCleanupHandler - MUST BE LAST (dashes, markdown, quotes, spacing)
        """
        preclean_handler = TextPreCleanHandler()
        date_handler = HungarianDateHandler()
        currency_handler = HungarianCurrencyHandler()
        multiplication_handler = HungarianMultiplicationHandler()
        measurement_handler = HungarianMeasurementHandler()
        number_handler = HungarianNumberHandler()
        dictionary_handler = DictionaryHandler(json_filename="dictionary.json")
        suffix_handler = HungarianSuffixHandler()
        tts_cleanup_handler = TTSCleanupHandler()

        preclean_handler.set_next(date_handler) \
            .set_next(currency_handler) \
            .set_next(multiplication_handler) \
            .set_next(measurement_handler) \
            .set_next(number_handler) \
            .set_next(dictionary_handler) \
            .set_next(suffix_handler) \
            .set_next(tts_cleanup_handler)

        return preclean_handler

    def normalize(self, text: str) -> str:
        """
        Executes the normalization chain on the input text.
        """
        return self._chain_head.handle(text)
