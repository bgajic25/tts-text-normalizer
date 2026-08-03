from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import CroatianCurrencyHandler
from .rules.date_handler import CroatianDateHandler
from .rules.dictionary_handler import CroatianDictionaryHandler
from .rules.measurement_handler import CroatianMeasurementHandler
from .rules.multiplication_handler import CroatianMultiplicationHandler
from .rules.number_handler import CroatianNumberHandler
from .rules.range_handler import CroatianRangeHandler
from .rules.sign_handler import CroatianSignHandler
from .rules.year_handler import CroatianYearHandler


class CroatianNormalizerStrategy(ChainNormalizerStrategy):
    """Croatian normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        CroatianRangeHandler,           # "0-100" -> "od 0 do 100" before dates/numbers
        CroatianSignHandler,            # after ranges: a range dash is never a sign
        CroatianDateHandler,            # before numbers break dates
        CroatianCurrencyHandler,
        CroatianDictionaryHandler,
        CroatianMultiplicationHandler,  # before YearHandler eats ×-operands
        CroatianMeasurementHandler,     # before YearHandler eats "100 km/h"
        CroatianYearHandler,            # year case inflection
        CroatianNumberHandler,          # generic numbers last of the value handlers
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
