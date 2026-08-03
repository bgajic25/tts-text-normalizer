import logging
import re
from re import Match

from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import HungarianBaseHandler
from .currency_handler import HungarianCurrencyHandler

logger = logging.getLogger(__name__)


class HungarianRangeHandler(HungarianBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with the Hungarian case-suffix pair
    -tól/-től ... -ig (vowel harmony picks the from-form, a final short
    a/e lengthens before the suffix):
    - "0-100"     -> "nullától százig"
    - "1941-1945" -> "ezerkilencszáznegyvenegytől ezerkilencszáznegyvenötig"

    Hungarian attaches the range suffixes to the endpoints, so the shared
    from_word/to_word insertion cannot express it. -ig must also close the
    FULL measure phrase ("száz kilométer per óráig", never "százig
    kilométer per óra"), so a known unit or currency marker right after the
    second number keeps the digits and parks "-ig" after the unit for the
    measurement/currency handler to verbalize and the suffix handler to
    fuse: "0-100 km/h" -> "nullától 100 km/h-ig" -> "nullától száz
    kilométer per óráig". A unit already carrying -ra/-re ("0-100 km/h-ra")
    flips the from-side to the delative pair -ról/-ről ("nulláról száz
    kilométer per órára"); any other unit suffix ("5-10 km-ig") is kept and
    only the from-suffix is added.

    The "between" construction is a POSTPOSITION in Hungarian ("10 és 20
    között"), not an opener, so the shared between_words/between_to_word
    hook — which only recognizes a word BEFORE the range and only swaps the
    joining word — cannot express it and stays unset. ``_BETWEEN`` looks
    ahead for the postposition instead: with one present, the suffix pair
    is dropped entirely and the bounds are merely joined by "és", because
    "között" governs nominative bounds ("10-20% között" -> "tíz és húsz
    százalék között", never "tíztől húsz százalékig között").

    Guards come from BaseRangeHandler (scores, times, ISO dates, chains,
    phone numbers, grouped thousands — see its docstring). Hungarian adds
    one: a following scale word ("1-2 millió Ft") blocks the range reading,
    because the suffixed endpoints would land inside another handler's
    phrase.
    """

    _BACK_VOWELS = "aáoóuú"
    _FRONT_VOWELS = "eéiíöőüű"

    #: Zero-width lookahead for a "között"-class postposition closing the
    #: range. It may follow the bounds directly ("1941-1945 között") or the
    #: spelled-out unit noun the abbreviation tail cannot capture ("10-20
    #: fok között") — but at most ONE word, and never an article, so the
    #: "között" of a LATER phrase ("5-10 méter a fák között") is not read
    #: as this range's postposition.
    _BETWEEN = (
        r"(?:(?=[ \u00A0]"
        r"(?:(?!(?:az?|egy)[ \u00A0])[a-záéíóöőúüű]+[ \u00A0])?"
        r"(?P<between>közötti|között|közti|közt|közé)\b))?"
    )

    def __init__(self) -> None:
        # No super().__init__(): with no from_word/to_word it would keep
        # the never-matching default pattern. Built here from the SHARED
        # guard pieces plus an optional trailing unit/currency token
        # (longest first so "km/h" beats "km"). Single alphabetic letters
        # ("m", "l") only match ATTACHED to the number, mirroring
        # BaseMeasurementHandler's false-positive guard ("1941-1945 m...").
        data = self._load_json_data("measurements.json")
        units = data.get("units", {}) if isinstance(data, dict) else {}
        tokens = set(units) | set(HungarianCurrencyHandler.symbol_map)

        def is_risky(token: str) -> bool:
            return len(token) == 1 and token.isalpha()

        spaced = sorted((t for t in tokens if not is_risky(t)), key=len, reverse=True)
        attached = sorted((t for t in tokens if is_risky(t)), key=len, reverse=True)

        alternatives = []
        if spaced:
            alternatives.append(
                rf"[ \u00A0]?(?:{'|'.join(re.escape(t) for t in spaced)})"
            )
        if attached:
            alternatives.append("|".join(re.escape(t) for t in attached))
        if alternatives:
            tail = (
                rf"(?P<tail>(?:{'|'.join(alternatives)})"
                rf"(?:-(?P<usuf>[a-záéíóöőúüű]+))?)?"
            )
        else:  # groups always present, never matching
            tail = r"(?P<tail>(?!x)x)?(?P<usuf>(?!x)x)?"

        self.pattern = re.compile(
            self.LEAD_GUARD + self.CORE + self.TRAIL_GUARD
            + r"(?![ \u00A0]?(?:millió|milliárd)\b)" + tail + r"(?![\w/])"
            + self._BETWEEN
        )

    def _replace(self, match: Match[str]) -> str:
        # Overrides the base _replace (not just _format_range): the captured
        # unit tail decides where the -ig suffix lands.
        try:
            a, b = match.group("a"), match.group("b")
            if not self._is_range(a, b):
                return match.group(0)
            tail = match.group("tail")
            if match.group("between"):
                return self._format_between(a, b, tail or "")
            if tail is None:
                return self._format_range(a, b, "")

            start_word = self._to_cardinal(int(a))
            unit_suffix = match.group("usuf")
            if unit_suffix in ("ra", "re"):
                # Motion onto a value ("0-100 km/h-ra gyorsul"): the
                # from-side takes the delative pair -ról/-ről.
                return f"{self._with_suffix(start_word, 'ról', 'ről')} {b}{tail}"
            start = self._with_suffix(start_word, "tól", "től")
            if unit_suffix is None:
                # Park -ig after the unit; the measurement/currency handler
                # verbalizes "<b> <unit>" and the suffix handler fuses "-ig"
                # ("nullától 100 km/h-ig" -> "... száz kilométer per óráig").
                return f"{start} {b}{tail}-ig"
            return f"{start} {b}{tail}"  # unit keeps its own suffix
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize range '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    def _format_between(self, a: str, b: str, tail: str) -> str:
        """"10", "20", "%" -> "10 és 20%", for a range closed by a
        "között"-class postposition already in the text.

        The postposition governs BARE endpoints, so no case suffix is added
        and nothing is parked after the unit — only the joining "és" is
        inserted. Both numbers stay digits so the measurement/currency and
        number handlers verbalize them as usual ("10 és 20% között" ->
        "tíz és húsz százalék között")."""
        return f"{a} és {b}{tail}"

    def _format_range(self, a: str, b: str, pre: str) -> str:
        """"0", "100", "" -> "nullától százig" (both endpoints as words)."""
        start = self._with_suffix(self._to_cardinal(int(a)), "tól", "től")
        return f"{start} {self._lengthen_final(self._to_cardinal(int(b)))}ig"

    def _with_suffix(self, word: str, back_form: str, front_form: str) -> str:
        """Attaches a two-form case suffix by vowel harmony:
        "nulla" -> "nullától", "öt" -> "öttől", "tíz" -> "tíztől"."""
        suffix = back_form if self._wants_back_suffix(word) else front_form
        return self._lengthen_final(word) + suffix

    @classmethod
    def _wants_back_suffix(cls, word: str) -> bool:
        """Vowel harmony from the LAST vowel of the word: back a/á/o/ó/u/ú
        selects -tól/-ról ("háromtól"), front selects -től/-ről ("öttől")."""
        for ch in reversed(word):
            c = ch.lower()
            if c in cls._BACK_VOWELS:
                return True
            if c in cls._FRONT_VOWELS:
                return False
        return True  # cardinals always have a vowel; back is the fallback

    @staticmethod
    def _lengthen_final(word: str) -> str:
        """A final short a/e lengthens before a case suffix
        ("nulla" + "-tól" -> "nullától")."""
        if word.endswith("a"):
            return word[:-1] + "á"
        if word.endswith("e"):
            return word[:-1] + "é"
        return word
