"""Shared sign handler ("-5 °C" -> "minus 5 °C")."""
import re

from .base_handler import LanguageBaseHandler, safe_replacement


class BaseSignHandler(LanguageBaseHandler):
    """
    Replaces a leading minus sign with the spoken word for it, BEFORE
    TTSCleanupHandler deletes every dash — otherwise a negative quantity is
    spoken as its positive counterpart ("-5 °C" -> "five degrees Celsius"),
    which inverts the meaning in exactly the domains TTS is used for
    (weather, finance, temperature).

    The number itself is left as digits: the currency/measurement/number
    handlers verbalize it afterwards, so units and decimals keep working
    ("-2,5 km" -> "minus 2,5 km" -> "minus two point five kilometers").

    A dash only counts as a sign when nothing numeric precedes it, so
    subtraction, scores and ranges are untouched:
    "3-1" and "5 - 3" keep their dash (the range handler has already
    consumed real ranges by this point), while "-5", "(-5)", ": -5" and a
    line-initial "-5" are signs. Both ASCII "-" and the true minus sign
    (U+2212) are recognized.

    Subclasses set ``minus_word``. A subclass that sets nothing is a no-op.
    """

    minus_word: str = ""

    #: A sign is only a sign where a NUMBER MAY START, so the character
    #: before it is allowlisted rather than blocklisted — an earlier
    #: blocklist kept letting new shapes through ("5.-7. Mai" ordinal date
    #: ranges, "50%-70%", "20\u00B0-25\u00B0", all of which became
    #: "...minus..."). Allowed: start of text, whitespace, and the opening
    #: punctuation a number can follow.
    #: A digit, a period, a unit symbol or a currency symbol before the
    #: dash therefore all block it, while "5 -3" (weather tables, "06:00
    #: -3 \u00B0C") is correctly signed: real subtraction is written with a
    #: space on BOTH sides ("5 - 3"), which the digit lookahead rejects.
    #:
    #: The allowlist MUST include every wrapper ``TTSCleanupHandler``
    #: strips \u2014 markdown ``*``/``_`` and all the quote characters. Those
    #: are removed later, so a sign left unrecognized behind one is not
    #: merely unspoken, it is DELETED with the wrapper and the value is
    #: spoken as its positive counterpart. "**-12 \u00B0C**" is the most
    #: common shape in LLM-written text, which is most of what a TTS
    #: pipeline sees.
    _CURRENCY_SYMBOLS = r"\u20AC$\u00A3\u00A5\u20B9\u20BF"
    _OPENERS = (
        r"\s(\[{"                       # whitespace and brackets
        r"\"'\u00AB\u00BB\u201C\u201D\u201E\u2018\u2019\u201A"  # quotes
        r"*_"                           # markdown emphasis
        r":;=~,"                        # punctuation a number may follow
    )
    _SIGN_PATTERN = (
        rf"(?:(?<=^)|(?<=[{_OPENERS}]))"
        rf"[-\u2212](?=[{_CURRENCY_SYMBOLS}]?\d)"
    )

    def __init__(self) -> None:
        if self.minus_word:
            self.pattern = re.compile(self._SIGN_PATTERN)
        # else: keep the never-matching default pattern (no-op handler).

    @safe_replacement
    def _replace(self) -> str:
        return f"{self.minus_word} "
