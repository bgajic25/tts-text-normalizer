import re

from app.normalizers.base import NormalizationHandler, NormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import FrenchCurrencyHandler
from .rules.date_handler import FrenchDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import FrenchMeasurementHandler
from .rules.multiplication_handler import FrenchMultiplicationHandler
from .rules.number_handler import FrenchNumberHandler

_VOWELS = "aeiouyàâéèêëïîôùûüœæhAEIOUYÀÂÉÈÊËÏÎÔÙÛÜŒÆH"


class FrenchNormalizerStrategy(NormalizerStrategy):
    """
    The concrete strategy for normalizing French text.
    It constructs and executes a chain of normalization handlers.
    """

    def __init__(self) -> None:
        self._chain_head: NormalizationHandler = self._build_chain()

    def _build_chain(self) -> NormalizationHandler:
        """
        Build the chain of responsibility in correct order:
        1. TextPreCleanHandler - MUST BE FIRST (strips emojis and URLs)
        2. DateHandler - before numbers break dates
        3. CurrencyHandler - handle €, $, £, etc.
        4. MultiplicationHandler - handle × (before general numbers)
        5. MeasurementHandler - handle m², km/h, etc.
        6. NumberHandler - handle remaining numbers
        7. DictionaryHandler - handle abbreviations/acronyms
        8. TTSCleanupHandler - MUST BE LAST (dashes, markdown, quotes, spacing)
        """
        preclean_handler = TextPreCleanHandler()
        date_handler = FrenchDateHandler()
        currency_handler = FrenchCurrencyHandler()
        multiplication_handler = FrenchMultiplicationHandler()
        measurement_handler = FrenchMeasurementHandler()
        number_handler = FrenchNumberHandler()
        dictionary_handler = DictionaryHandler(json_filename="dictionary.json")
        tts_cleanup_handler = TTSCleanupHandler()

        preclean_handler.set_next(date_handler) \
            .set_next(currency_handler) \
            .set_next(multiplication_handler) \
            .set_next(measurement_handler) \
            .set_next(number_handler) \
            .set_next(dictionary_handler) \
            .set_next(tts_cleanup_handler)

        return preclean_handler

    def normalize(self, text: str) -> str:
        text = self._chain_head.handle(text)
        # French elision: de/la + vowel -> d'/l' (kept after the chain — the
        # TTSCleanupHandler preserves intra-word apostrophes).
        text = re.sub(rf"\bde\s+([{_VOWELS}])", r"d'\1", text)
        text = re.sub(rf"\bla\s+([{_VOWELS}])", r"l'\1", text)
        return text
