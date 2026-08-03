from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import PolishCurrencyHandler
from .rules.date_handler import PolishDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import PolishMeasurementHandler
from .rules.multiplication_handler import PolishMultiplicationHandler
from .rules.number_handler import PolishNumberHandler
from .rules.phone_handler import PolishPhoneHandler
from .rules.range_handler import PolishRangeHandler
from .rules.sign_handler import PolishSignHandler
from .rules.year_handler import PolishYearHandler


class PolishNormalizerStrategy(ChainNormalizerStrategy):
    """Polish normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        PolishPhoneHandler,             # cued phone numbers before they fuse
        PolishRangeHandler,             # "0-100" -> "od 0 do 100" before dashes die
        PolishSignHandler,              # after ranges: a range dash is never a sign
        PolishDateHandler,              # before numbers break dates
        PolishCurrencyHandler,
        DictionaryHandler,
        PolishMultiplicationHandler,    # before YearHandler eats ×-operands
        PolishMeasurementHandler,       # before YearHandler eats "100 km/h"
        PolishYearHandler,              # year case inflection
        PolishNumberHandler,            # generic numbers last of the value handlers
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
