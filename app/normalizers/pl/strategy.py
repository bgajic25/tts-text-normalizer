from app.normalizers.base import NormalizationHandler, NormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import PolishCurrencyHandler
from .rules.date_handler import PolishDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import PolishMeasurementHandler
from .rules.multiplication_handler import PolishMultiplicationHandler
from .rules.number_handler import PolishNumberHandler
from .rules.year_handler import PolishYearHandler


class PolishNormalizerStrategy(NormalizerStrategy):
    """
    The concrete strategy for normalizing Polish text.
    It constructs and executes a chain of normalization handlers.
    """

    def __init__(self) -> None:
        self._chain_head: NormalizationHandler = self._build_chain()

    def _build_chain(self) -> NormalizationHandler:
        """
        Build the chain of responsibility in correct order ("Group A"):
        1. TextPreCleanHandler - MUST BE FIRST (strips emojis and URLs)
        2. DateHandler - before numbers break dates
        3. CurrencyHandler - handle €, $, PLN, etc.
        4. DictionaryHandler - phrase replacements
        5. MultiplicationHandler - handle × (before YearHandler eats
           3-4 digit operands: "5×100" must not become "pięć×sto")
        6. MeasurementHandler - before YearHandler eats 3-4 digit
           quantities ("670 kW" must not become "sześćset siedemdziesiąt kW")
        7. YearHandler - "w 2023 roku"/"2023 r." year case inflection
        8. NumberHandler - handle remaining numbers
        9. TTSCleanupHandler - MUST BE LAST (dashes, markdown, quotes, spacing)
        """
        preclean_handler = TextPreCleanHandler()
        date_handler = PolishDateHandler()
        currency_handler = PolishCurrencyHandler()
        dictionary_handler = DictionaryHandler(json_filename="dictionary.json")
        multiplication_handler = PolishMultiplicationHandler()
        measurement_handler = PolishMeasurementHandler()
        year_handler = PolishYearHandler()
        number_handler = PolishNumberHandler()
        tts_cleanup_handler = TTSCleanupHandler()

        preclean_handler.set_next(date_handler) \
            .set_next(currency_handler) \
            .set_next(dictionary_handler) \
            .set_next(multiplication_handler) \
            .set_next(measurement_handler) \
            .set_next(year_handler) \
            .set_next(number_handler) \
            .set_next(tts_cleanup_handler)

        return preclean_handler

    def normalize(self, text: str) -> str:
        """
        Executes the normalization chain on the input text.
        """
        return self._chain_head.handle(text)
