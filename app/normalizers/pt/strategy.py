from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import PortugueseCurrencyHandler
from .rules.date_handler import PortugueseDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import PortugueseMeasurementHandler
from .rules.multiplication_handler import PortugueseMultiplicationHandler
from .rules.number_handler import PortugueseNumberHandler
from .rules.range_handler import PortugueseRangeHandler
from .rules.sign_handler import PortugueseSignHandler


class PortugueseNormalizerStrategy(ChainNormalizerStrategy):
    """Portuguese normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        PortugueseRangeHandler,         # "0-100" -> "de 0 a 100" before dashes die
        PortugueseSignHandler,          # after ranges: a range dash is never a sign
        PortugueseDateHandler,          # before numbers break dates
        PortugueseCurrencyHandler,
        PortugueseMultiplicationHandler,# × before generic numbers
        PortugueseMeasurementHandler,
        PortugueseNumberHandler,        # generic numbers last of the value handlers
        DictionaryHandler,
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )
