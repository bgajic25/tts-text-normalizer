import re

from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import NepaliCurrencyHandler
from .rules.date_handler import NepaliDateHandler
from .rules.dictionary_handler import DictionaryHandler
from .rules.measurement_handler import NepaliMeasurementHandler
from .rules.multiplication_handler import NepaliMultiplicationHandler
from .rules.number_handler import NepaliNumberHandler
from .rules.range_handler import ATTACH_MARKER, NepaliRangeHandler
from .rules.sign_handler import NepaliSignHandler

# --- Post-chain postposition attachment (needs verbalized numbers) ----------

# Standard Nepali orthography writes the range postpositions ATTACHED to
# their host ("शून्यदेखि", "घण्टासम्म"), but NepaliRangeHandler must emit
# them detached while the endpoints are still digits (see its docstring).
# It prefixes each one with ATTACH_MARKER; deleting the marker together
# with the whitespace before it — after the chain has verbalized numbers
# and units — turns the marked gap into the attached spelling.
_ATTACH_POSTPOSITION = re.compile(rf"[ \u00A0]+{ATTACH_MARKER}")


class NepaliNormalizerStrategy(ChainNormalizerStrategy):
    """Nepali normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        NepaliRangeHandler,             # "0-100" -> "0 देखि 100 सम्म" before numbers
        NepaliSignHandler,              # after ranges: a range dash is never a sign
        NepaliDateHandler,              # before numbers break dates
        NepaliCurrencyHandler,
        NepaliMultiplicationHandler,    # × before generic numbers
        NepaliMeasurementHandler,
        NepaliNumberHandler,            # generic numbers last of the value handlers
        DictionaryHandler,
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )

    def normalize(self, text: str) -> str:
        """Runs the chain, then attaches the range postpositions देखि/सम्म
        to the verbalized word before them (the ATTACH_MARKER contract
        with NepaliRangeHandler). Any stray marker is dropped afterwards
        so it can never leak into TTS output.

        The marker is stripped from the INPUT first: it is a private-use
        character that never occurs in real text, but hostile input
        containing one would otherwise join the contract and lose the
        whitespace the attach pass deletes ("गति  <marker>बढ्यो" ->
        "गतिबढ्यो"). Only markers this chain emitted can survive here."""
        text = text.replace(ATTACH_MARKER, "")
        text = super().normalize(text)
        text = _ATTACH_POSTPOSITION.sub("", text)
        return text.replace(ATTACH_MARKER, "")
