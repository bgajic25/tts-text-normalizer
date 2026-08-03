"""Shared numeric-range handler ("0-100" -> "from 0 to 100")."""
import logging
import re
from re import Match

from .base_handler import LanguageBaseHandler

logger = logging.getLogger(__name__)


class BaseRangeHandler(LanguageBaseHandler):
    """
    Reads an ascending numeric range "N-M" as spoken words BEFORE
    TTSCleanupHandler splits every dash into a space (which would lose the
    range meaning: "0-100 km/h" -> "zero one hundred kilometers per hour").

    Behavior:
    - Only ASCENDING pairs are ranges ("0-100", "1941-1945"). Non-ascending
      pairs ("3-1", "2-2") are left alone — they are usually scores. The
      residual ambiguity (an ascending score like "1-3") is accepted and
      documented in the grammar corpus.
    - If the language's own from-word already precedes the range
      ("von 0-100"), only the to-word is inserted ("von 0 bis 100").
    - The numbers stay digits; later handlers (measurement/year/number)
      convert them, so units and inflection keep working:
      "0-100 km/h" -> "from 0 to 100 km/h" -> "from zero to one hundred
      kilometers per hour".

    WHAT IS DELIBERATELY NOT A RANGE (see ``LEAD_GUARD``/``TRAIL_GUARD``/
    ``_is_range`` — every one of these is a real input shape that a naive
    "\\d+-\\d+" pattern gets wrong):
    - times of day, "10:00-11:30"    (a ':' on either side)
    - amounts after a symbol, "$5-10" (the symbol would be stranded with no
      number to attach to; a suffix symbol "5-10 €" IS a range and works)
    - space/NBSP-grouped thousands, "1 000-2 000" (the inner "000-2")
    - decimal pairs, "1,5-2,5"       (a '.'/',' next to a bound)
    - ISO dates and longer chains, "2023-12-25", "0-100-200", "1 - 2 - 3"
    - phone numbers, "555-1234"      (the NNN-NNNN shape; this also loses
      genuine 3-digit-to-4-digit ranges, which are far rarer)
    - line breaks: a dash starting the next line is a bullet, not a range.

    Subclasses set ``from_word``/``to_word`` (and optionally
    ``from_word_alternatives`` for recognizing an already-present
    from-word). Languages whose range grammar is not word-insertion
    (Hungarian case suffixes, Nepali postpositions) build their own pattern
    from ``LEAD_GUARD``/``CORE``/``TRAIL_GUARD`` and override ``_replace``
    — they must NOT hand-roll the guards, or they inherit the bugs listed
    above. A subclass that sets nothing stays a no-op.
    """

    from_word: str = ""
    to_word: str = ""
    #: Forms recognized as an already-present from-word. Defaults to
    #: (from_word,) when empty.
    from_word_alternatives: tuple[str, ...] = ()
    #: "Between"-class openers, which take a DIFFERENT joining word:
    #: English "between X and Y", not "between from X to Y". Without this,
    #: an already-present opener got a second one ("Between from ten to
    #: twenty percent"). Set both or neither.
    between_words: tuple[str, ...] = ()
    between_to_word: str = ""

    #: Pattern pieces. Reuse these when building a custom pattern.
    #: Every guard is deliberately NARROW: it must reject its bad shape
    #: without rejecting ordinary text that merely surrounds a real range
    #: (a preceding year, a trailing label colon, ...).
    LEAD_GUARD = (
        r"(?<![\d.,:\u2013\u2014-])"                 # not inside a number/decimal/time
        r"(?<![\u2013\u2014-][ \u00A0])"             # not a link of a spaced chain
        r"(?!(?<=\d[ \u00A0])\d{3}[ \u00A0]*[-\u2013\u2014])"  # not "1 000-2 000"
        r"(?<![\u20AC$\u00A3\u00A5\u20B9\u20BF])"  # symbol would be stranded
        r"(?<![\u20AC$\u00A3\u00A5\u20B9\u20BF][ \u00A0])"
    )
    CORE = (
        r"(?P<a>\d{1,4})[ \u00A0]*[-\u2013\u2014][ \u00A0]*(?P<b>\d{1,4})"
    )
    TRAIL_GUARD = (
        r"(?!\d)"                                     # not a longer number
        r"(?!:\d)"                                    # not a time ("9-17:30")
        r"(?![.,]\d)"                                 # not a decimal ("1-2,5")
        r"(?![ \u00A0]\d{3}(?!\d))"                 # not grouped thousands
        r"(?![ \u00A0]*[-\u2013\u2014][ \u00A0]*\d)"  # not a chain "0-100-200"
    )

    def __init__(self) -> None:
        if not (self.from_word or self.to_word):
            return  # no-op handler: keep the never-matching default pattern

        recognized = self.from_word_alternatives or (
            (self.from_word,) if self.from_word else ()
        )
        recognized = tuple(recognized) + tuple(self.between_words)
        if recognized:
            alternation = "|".join(re.escape(w) for w in recognized)
            pre = rf"(?P<pre>\b(?:{alternation})[ \u00A0]+)?"
        else:
            pre = r"(?P<pre>(?!x)x)?"  # group always present, never matches
        self.pattern = re.compile(
            pre + self.LEAD_GUARD + self.CORE + self.TRAIL_GUARD,
            re.IGNORECASE,
        )

    @staticmethod
    def _is_range(a: str, b: str) -> bool:
        """Whether a matched pair is a real ascending range."""
        if int(a) >= int(b):
            return False  # "3-1", "2-2": score-like
        if len(a) == 3 and len(b) == 4:
            return False  # "555-1234": phone-number shape
        return True

    def _replace(self, match: Match[str]) -> str:
        try:
            a, b = match.group("a"), match.group("b")
            if not self._is_range(a, b):
                return match.group(0)
            return self._format_range(a, b, match.group("pre") or "")
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize range '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    def _format_range(self, a: str, b: str, pre: str) -> str:
        """"0", "100", "" -> "from 0 to 100".

        An opener already in the text is kept, never duplicated:
        "von 0-100" -> "von 0 bis 100", "between 10-20" -> "between 10
        and 20" (a "between"-class opener switches the joining word).
        """
        opener = pre.strip()
        joiner = self.to_word
        if opener and opener.lower() in {w.lower() for w in self.between_words}:
            joiner = self.between_to_word or self.to_word
        elif not opener:
            opener = self.from_word

        parts = [opener] if opener else []
        parts.append(a)
        if joiner:
            parts.append(joiner)
        parts.append(b)
        return " ".join(parts)
