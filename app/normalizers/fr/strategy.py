from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import FrenchCurrencyHandler
from .rules.date_handler import FrenchDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import FrenchMeasurementHandler
from .rules.multiplication_handler import FrenchMultiplicationHandler
from .rules.number_handler import FrenchNumberHandler
from .rules.range_handler import FrenchRangeHandler
from .rules.sign_handler import FrenchSignHandler


class FrenchNormalizerStrategy(ChainNormalizerStrategy):
    """French normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        FrenchRangeHandler,             # "0-100" -> "de 0 à 100" before dashes die
        FrenchSignHandler,              # after ranges: a range dash is never a sign
        FrenchDateHandler,              # before numbers break dates
        FrenchCurrencyHandler,
        FrenchMultiplicationHandler,    # × before generic numbers
        FrenchMeasurementHandler,
        FrenchNumberHandler,            # generic numbers last of the value handlers
        DictionaryHandler,
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
