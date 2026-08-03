from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import SlovenianCurrencyHandler
from .rules.date_handler import SlovenianDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import SlovenianMeasurementHandler
from .rules.multiplication_handler import SlovenianMultiplicationHandler
from .rules.number_handler import SlovenianNumberHandler
from .rules.range_handler import SlovenianRangeHandler
from .rules.sign_handler import SlovenianSignHandler
from .rules.year_handler import SlovenianYearHandler


class SlovenianNormalizerStrategy(ChainNormalizerStrategy):
    """Slovenian normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        SlovenianRangeHandler,          # "0-100" -> "od 0 do 100" before dates/numbers
        SlovenianSignHandler,           # after ranges: a range dash is never a sign
        SlovenianDateHandler,           # before numbers break dates
        SlovenianCurrencyHandler,
        DictionaryHandler,
        SlovenianMultiplicationHandler, # before YearHandler eats ×-operands
        SlovenianMeasurementHandler,    # before YearHandler eats "100 km/h"
        SlovenianYearHandler,           # year case inflection
        SlovenianNumberHandler,         # generic numbers last of the value handlers
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
