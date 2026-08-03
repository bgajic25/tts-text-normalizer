from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import GreekCurrencyHandler
from .rules.date_handler import GreekDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import GreekMeasurementHandler
from .rules.multiplication_handler import GreekMultiplicationHandler
from .rules.number_handler import GreekNumberHandler
from .rules.range_handler import GreekRangeHandler
from .rules.sign_handler import GreekSignHandler


class GreekNormalizerStrategy(ChainNormalizerStrategy):
    """Greek normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        GreekRangeHandler,              # "0-100" -> "από 0 έως 100" before dashes die
        GreekSignHandler,               # after ranges: a range dash is never a sign
        GreekDateHandler,               # before numbers break dates
        GreekCurrencyHandler,
        GreekMultiplicationHandler,     # × before generic numbers
        GreekMeasurementHandler,
        GreekNumberHandler,             # generic numbers last of the value handlers
        DictionaryHandler,
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
