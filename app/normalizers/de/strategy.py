from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import GermanCurrencyHandler
from .rules.date_handler import GermanDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import GermanMeasurementHandler
from .rules.multiplication_handler import GermanMultiplicationHandler
from .rules.number_handler import GermanNumberHandler
from .rules.range_handler import GermanRangeHandler
from .rules.sign_handler import GermanSignHandler


class GermanNormalizerStrategy(ChainNormalizerStrategy):
    """German normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        GermanRangeHandler,             # "0-100" -> "von 0 bis 100" before dashes die
        GermanSignHandler,              # after ranges: a range dash is never a sign
        GermanDateHandler,              # before numbers break dates
        GermanCurrencyHandler,
        GermanMultiplicationHandler,    # × before generic numbers
        GermanMeasurementHandler,
        GermanNumberHandler,            # generic numbers last of the value handlers
        DictionaryHandler,
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
