from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import SerbianCurrencyHandler
from .rules.date_handler import SerbianDateHandler
from .rules.dictionary_handler import SerbianDictionaryHandler
from .rules.measurement_handler import SerbianMeasurementHandler
from .rules.multiplication_handler import SerbianMultiplicationHandler
from .rules.number_handler import SerbianNumberHandler
from .rules.phone_handler import SerbianPhoneHandler
from .rules.range_handler import SerbianRangeHandler
from .rules.sign_handler import SerbianSignHandler
from .rules.year_handler import SerbianYearHandler


class SerbianNormalizerStrategy(ChainNormalizerStrategy):
    """Serbian normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        SerbianPhoneHandler,            # cued phone numbers before they fuse
        SerbianRangeHandler,            # "0-100" -> "od 0 do 100" before dashes die
        SerbianSignHandler,             # after ranges: a range dash is never a sign
        SerbianDateHandler,             # before numbers break dates
        SerbianCurrencyHandler,
        SerbianDictionaryHandler,
        SerbianMultiplicationHandler,   # before SerbianYearHandler eats ×-operands
        SerbianMeasurementHandler,      # before SerbianYearHandler eats "100 km/h"
        SerbianYearHandler,             # year case inflection
        SerbianNumberHandler,           # generic numbers last of the value handlers
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
