import re

from app.normalizers.base import NormalizationHandler, NormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import CurrencyHandler
from .rules.date_handler import DateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import MeasurementHandler
from .rules.multiplication_handler import MultiplicationHandler
from .rules.number_handler import NumberHandler
from .rules.year_handler import YearHandler


class RussianNormalizerStrategy(NormalizerStrategy):
    """
    The concrete strategy for normalizing Russian text.
    It constructs and executes a chain of normalization handlers.
    """

    def __init__(self) -> None:
        self._chain_head: NormalizationHandler = self._build_chain()

    def _build_chain(self) -> NormalizationHandler:
        """
        Build the chain of responsibility in correct order:
        1. TextPreCleanHandler - MUST BE FIRST (strips emojis and URLs)
        2. DateHandler - before numbers break dates
        3. CurrencyHandler - handle €, $, EUR, etc.
        4. DictionaryHandler - phrase replacements
        5. MultiplicationHandler - handle × (before YearHandler eats
           3-4 digit operands: "5×100" must not become "пять×сто")
        6. MeasurementHandler - before YearHandler eats 3-4 digit
           quantities ("100 km/h" must not become "сто km/h")
        7. YearHandler - year case inflection (года/году/год...)
        8. NumberHandler - handle remaining numbers
        9. TTSCleanupHandler - MUST BE LAST (dashes, markdown, quotes, spacing)
        """
        preclean_handler = TextPreCleanHandler()
        date_handler = DateHandler()
        currency_handler = CurrencyHandler()
        dictionary_handler = DictionaryHandler(json_filename="dictionary.json")
        multiplication_handler = MultiplicationHandler()
        measurement_handler = MeasurementHandler()
        year_handler = YearHandler()
        number_handler = NumberHandler()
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
        Executes the normalization chain on the input text, then applies
        the feminine-gender agreement fixes (два/один -> две/одна before
        feminine nouns) that need whole-sentence context.
        """
        text = self._chain_head.handle(text)
        # Fix feminine gender: два/один → две/одна before feminine nouns
        _fem_gen_sg = r'(секунды|минуты|миллисекунды)'
        _fem_nom_sg = r'(секунда|минута|миллисекунда)'
        # Decimal part directly before the noun:
        # "запятая два секунды" → "запятая две секунды"
        text = re.sub(rf'\bдва\s+{_fem_gen_sg}\b', r'две \1', text)
        text = re.sub(rf'\bодин\s+{_fem_gen_sg}\b', r'одна \1', text)
        text = re.sub(rf'\bодин\s+{_fem_nom_sg}\b', r'одна \1', text)
        # Whole-number part before "запятая":
        # "два запятая X секунды" → "две запятая X секунды"
        text = re.sub(
            rf'\bдва\s+запятая\s+(\S+\s+){_fem_gen_sg}\b', r'две запятая \1\2', text
        )
        text = re.sub(
            rf'\bодин\s+запятая\s+(\S+\s+){_fem_gen_sg}\b', r'одна запятая \1\2', text
        )
        return text
