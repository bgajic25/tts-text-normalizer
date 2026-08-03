from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import MalteseCurrencyHandler
from .rules.date_handler import MalteseDateHandler
from .rules.dictionary_handler import MalteseDictionaryHandler
from .rules.measurement_handler import MalteseMeasurementHandler
from .rules.multiplication_handler import MalteseMultiplicationHandler
from .rules.number_handler import MalteseNumberHandler
from .rules.range_handler import MalteseRangeHandler
from .rules.sign_handler import MalteseSignHandler


class MalteseNormalizerStrategy(ChainNormalizerStrategy):
    """Maltese normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        MalteseRangeHandler,            # "0-100" -> "minn 0 sa 100" before dashes die
        MalteseSignHandler,             # after ranges: a range dash is never a sign
        MalteseDateHandler,             # before numbers break dates
        MalteseCurrencyHandler,
        MalteseMultiplicationHandler,   # × before generic numbers
        MalteseMeasurementHandler,
        MalteseNumberHandler,           # generic numbers last of the value handlers
        MalteseDictionaryHandler,
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
