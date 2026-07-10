from app.normalizers.base import NormalizationHandler, NormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import NepaliCurrencyHandler
from .rules.date_handler import NepaliDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import NepaliMeasurementHandler
from .rules.multiplication_handler import NepaliMultiplicationHandler
from .rules.number_handler import NepaliNumberHandler


class NepaliNormalizerStrategy(NormalizerStrategy):
    """
    The concrete strategy for normalizing Nepali text.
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
        5. MeasurementHandler - handle km, kg, °C, etc.
        6. NumberHandler - handle remaining numbers
        7. DictionaryHandler - phrase replacements
        8. TTSCleanupHandler - MUST BE LAST (dashes, markdown, quotes, spacing)
        """
        preclean_handler = TextPreCleanHandler()
        date_handler = NepaliDateHandler()
        currency_handler = NepaliCurrencyHandler()
        multiplication_handler = NepaliMultiplicationHandler()
        measurement_handler = NepaliMeasurementHandler()
        number_handler = NepaliNumberHandler()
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
        Executes the normalization chain on the input text.
        """
        return self._chain_head.handle(text)
