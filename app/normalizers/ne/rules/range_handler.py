import logging
import re
from re import Match

from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import NepaliBaseHandler
from .currency_handler import NepaliCurrencyHandler

logger = logging.getLogger(__name__)

#: Attachment marker prefixed to each emitted postposition.
#: Mid-pipeline the range endpoints are still digits, so the postpositions
#: must stay space-separated; once the later handlers have verbalized the
#: digits, NepaliNormalizerStrategy's post-chain pass deletes the marker
#: together with the space before it, attaching the postposition to its
#: host as standard orthography demands ("शून्यदेखि"). A private-use
#: character never occurs in real input and passes untouched through every
#: later handler (it is not a word char, dash, markdown, quote or bullet).
ATTACH_MARKER = "\ue000"

#: A Devanagari sign or word character, used as a negative lookahead so the
#: postpositions below only match as WHOLE words. ``\b``/``(?!\w)`` cannot
#: do that job here: Python's ``\w`` excludes the virama and the vowel
#: signs (Unicode marks), so "सम्म(?!\w)" happily matches inside "सम्मान"
#: ("respect") and "बीच(?!\w)" inside "बिचरा" ("poor thing").
_NOT_WORD = r"(?![ऀ-ॿ\w])"

#: "between": the range opener Nepali puts AFTER the pair, with the case
#: suffixes it takes (बीचमा, बीचबाट, ...; बिच is the common short-i
#: spelling). It asks for the coordinate pair "X र Y बीच", never for
#: देखि ... सम्म on top of it — see ``_replace``.
_BETWEEN = r"(?:बीच|बिच)(?:मा|मै|को|का|बाट|तिर)?"
#: Genitive linking the pair to बीच ("10-20 को बीचमा").
_GENITIVE = r"(?:को|का|कै)"
#: "up to": the range's own closing postposition, already in the text
#: ("1941-1945 सम्म"), with the suffixes it takes (सम्मको, सम्ममा, ...).
_UPTO = r"सम्म(?:मा|मै|को|का)?"

#: Optional postposition ALREADY present right after the pair. It is
#: captured (not merely looked ahead) because it has to be re-emitted
#: behind an ATTACH_MARKER: left in place it would lose its attachment,
#: and where the text attaches it itself ("10-20को बीचमा") it would keep
#: "20को" glued together, leaving the number handler no bare "20" to
#: verbalize.
_TAIL = (
    rf"(?:[ \u00A0]*"
    rf"(?:(?:(?P<gen>{_GENITIVE})[ \u00A0]*)?(?P<between>{_BETWEEN})"
    rf"|(?P<upto>{_UPTO}))"
    rf"{_NOT_WORD})?"
)


class NepaliRangeHandler(NepaliBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with the postposition pair देखि ... सम्म:
    - "0-100 km/h" -> "शून्यदेखि एक सय किलोमिटर प्रति घण्टासम्म"
    - "1941-1945"  -> "... एकचालिसदेखि ... पैँतालिससम्म"

    Nepali marks a range with postpositions AFTER each endpoint (देखि
    "from", सम्म "up to"), not with words before them, so the shared
    from_word/to_word insertion cannot express it. सम्म must also follow
    the FULL measure phrase ("एक सय किलोमिटर प्रति घण्टासम्म"), so a known
    unit OR suffix currency marker right after the second number is pulled
    inside the range before सम्म — inserting सम्म between number and
    marker would both misplace the postposition and strand the marker
    unconverted (the measurement/currency handlers need the digits
    adjacent to it, and a stranded "€" would reach TTS raw).

    An opener already in the text is used, never duplicated (``_TAIL``).
    Nepali puts that opener AFTER the pair, so the shared
    ``between_words``/``between_to_word`` hooks — which recognize a word
    BEFORE it — cannot express it and stay unset; the equivalent is done
    here:
    - "1941-1945 सम्म" -> "... पैँतालिससम्म"   (not "... पैँतालिससम्म सम्म")
    - "10-20 बीचमा"    -> "दश र बिसबीचमा"      ("between ten and twenty":
      बीच joins its pair with र, and देखि ... सम्म on top of it would
      read "from ten up to twenty between")
    - "10-20 को बीचमा" -> "दश र बिसको बीचमा"

    Standard orthography attaches the postpositions to their host, but
    here they are emitted space-separated with an ``ATTACH_MARKER`` prefix:
    mid-pipeline the endpoints are still digits, and "100सम्म" would hide
    the word boundary the later number/measurement handlers need. The
    strategy's post-chain pass turns the marked gap into the attached
    spelling after those handlers have run (see ``ATTACH_MARKER``).

    The numbers stay digits here; the measurement/number handlers verbalize
    them later. Guards come from BaseRangeHandler (scores, times, ISO
    dates, chains, phone numbers, grouped thousands).
    """

    def __init__(self) -> None:
        # No super().__init__(): with no from_word/to_word it would keep
        # the never-matching default pattern. Built here from the SHARED
        # guard pieces plus an optional trailing unit/currency token:
        # keys of measurements.json AND of the currency symbol_map, so
        # "5-10 €" keeps "10 €" together for NepaliCurrencyHandler
        # instead of stranding a raw symbol outside सम्म. Longest
        # first, so "km/h" beats "km". The postposition tail comes last:
        # it follows the whole measure phrase ("100 km/h सम्म").
        data = self._load_json_data("measurements.json")
        units = data.get("units", {}) if isinstance(data, dict) else {}
        tokens = set(units) | set(NepaliCurrencyHandler.symbol_map)
        if tokens:
            unit_alt = "|".join(
                re.escape(u) for u in sorted(tokens, key=len, reverse=True)
            )
            unit = rf"(?P<unit>[ \u00A0]?(?:{unit_alt})(?![\w/]))?"
        else:
            unit = r"(?P<unit>(?!x)x)?"  # group always present, never matches
        self.pattern = re.compile(
            self.LEAD_GUARD + self.CORE + self.TRAIL_GUARD + unit + _TAIL
        )

    def _replace(self, match: Match[str]) -> str:
        # Overrides the base _replace (not just _format_range): the unit
        # or currency marker captured by the Nepali pattern must travel
        # with the second number, and the postpositions go after the
        # endpoints instead of words going before them.
        try:
            a, b = match.group("a"), match.group("b")
            if not self._is_range(a, b):
                return match.group(0)
            unit = match.group("unit") or ""
            between = match.group("between")
            if between:
                # "between" is already in the text: it wants the pair
                # coordinated with र ("10-20 को बीचमा" -> "दश र बिसको
                # बीचमा"), and देखि/सम्म would be a second opener.
                gen = match.group("gen")
                tail = f"{gen} {between}" if gen else between
                return f"{a} र {b}{unit} {ATTACH_MARKER}{tail}"
            # A सम्म already in the text closes the range itself; only a
            # missing one is added.
            upto = match.group("upto") or "सम्म"
            return (
                f"{a} {ATTACH_MARKER}देखि {b}{unit} {ATTACH_MARKER}{upto}"
            )
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize range '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)
