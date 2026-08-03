from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import SpanishCurrencyHandler
from .rules.date_handler import SpanishDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import SpanishMeasurementHandler
from .rules.multiplication_handler import SpanishMultiplicationHandler
from .rules.number_handler import SpanishNumberHandler
from .rules.range_handler import SpanishRangeHandler
from .rules.sign_handler import SpanishSignHandler


class SpanishNormalizerStrategy(ChainNormalizerStrategy):
    """Spanish normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        SpanishRangeHandler,            # "0-100" -> "de 0 a 100" before dashes die
        SpanishSignHandler,             # after ranges: a range dash is never a sign
        SpanishDateHandler,             # before numbers break dates
        SpanishCurrencyHandler,
        SpanishMultiplicationHandler,   # × before generic numbers
        SpanishMeasurementHandler,
        SpanishNumberHandler,           # generic numbers last of the value handlers
        DictionaryHandler,
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
