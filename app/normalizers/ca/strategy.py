from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import CatalanCurrencyHandler
from .rules.date_handler import CatalanDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import CatalanMeasurementHandler
from .rules.multiplication_handler import CatalanMultiplicationHandler
from .rules.number_handler import CatalanNumberHandler
from .rules.range_handler import CatalanRangeHandler
from .rules.sign_handler import CatalanSignHandler


class CatalanNormalizerStrategy(ChainNormalizerStrategy):
    """Catalan normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        CatalanRangeHandler,            # "0-100" -> "de 0 a 100" before dashes die
        CatalanSignHandler,             # after ranges: a range dash is never a sign
        CatalanDateHandler,             # before numbers break dates
        CatalanCurrencyHandler,
        CatalanMultiplicationHandler,   # × before generic numbers
        CatalanMeasurementHandler,
        CatalanNumberHandler,           # generic numbers last of the value handlers
        DictionaryHandler,
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
