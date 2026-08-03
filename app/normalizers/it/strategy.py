from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import ItalianCurrencyHandler
from .rules.date_handler import ItalianDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import ItalianMeasurementHandler
from .rules.multiplication_handler import ItalianMultiplicationHandler
from .rules.number_handler import ItalianNumberHandler
from .rules.range_handler import ItalianRangeHandler
from .rules.sign_handler import ItalianSignHandler


class ItalianNormalizerStrategy(ChainNormalizerStrategy):
    """Italian normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        ItalianRangeHandler,            # "0-100" -> "da 0 a 100" before dashes die
        ItalianSignHandler,             # after ranges: a range dash is never a sign
        ItalianDateHandler,             # before numbers break dates
        ItalianCurrencyHandler,
        ItalianMultiplicationHandler,   # × before generic numbers
        ItalianMeasurementHandler,
        ItalianNumberHandler,           # generic numbers last of the value handlers
        DictionaryHandler,
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
