from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import EnglishCurrencyHandler
from .rules.date_handler import EnglishDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import EnglishMeasurementHandler
from .rules.multiplication_handler import EnglishMultiplicationHandler
from .rules.number_handler import EnglishNumberHandler
from .rules.range_handler import EnglishRangeHandler
from .rules.sign_handler import EnglishSignHandler


class EnglishNormalizerStrategy(ChainNormalizerStrategy):
    """English normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        EnglishRangeHandler,            # "0-100" before the dash cleanup splits it
        EnglishSignHandler,             # after ranges: a range dash is never a sign
        EnglishDateHandler,             # before numbers break dates
        EnglishCurrencyHandler,
        EnglishMultiplicationHandler,   # × before generic numbers
        EnglishMeasurementHandler,
        EnglishNumberHandler,           # generic numbers last of the value handlers
        DictionaryHandler,
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
