import re

from app.normalizers.base import NormalizationHandler, NormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import CatalanCurrencyHandler
from .rules.date_handler import CatalanDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import CatalanMeasurementHandler
from .rules.multiplication_handler import CatalanMultiplicationHandler
from .rules.number_handler import CatalanNumberHandler


class CatalanNormalizerStrategy(NormalizerStrategy):
    """
    The concrete strategy for normalizing Catalan text.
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
        5. MeasurementHandler - handle km, kg, km/h, etc.
        6. NumberHandler - handle remaining numbers
        7. DictionaryHandler - phrase replacements
        8. TTSCleanupHandler - MUST BE LAST (dashes, markdown, quotes, spacing)
        """
        preclean_handler = TextPreCleanHandler()
        date_handler = CatalanDateHandler()
        currency_handler = CatalanCurrencyHandler()
        multiplication_handler = CatalanMultiplicationHandler()
        measurement_handler = CatalanMeasurementHandler()
        number_handler = CatalanNumberHandler()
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
        """
        Executes the normalization chain, then applies Catalan elision.
        The elision apostrophes are created AFTER TTSCleanupHandler runs,
        so they are never stripped by the cleanup rules.
        """
        text = self._chain_head.handle(text)
        # Catalan elision: de/la + vowel -> d'/l'
        text = re.sub(r"\bde\s+([aeiouhàèéíïòóúüAEIOUHÀÈÉÍÏÒÓÚÜ])", r"d'\1", text)
        text = re.sub(r"\bla\s+([aeiouhàèéíïòóúüAEIOUHÀÈÉÍÏÒÓÚÜ])", r"l'\1", text)
        return text
