"""Polish phone numbers: cue-anchored, so dialing groups are not fused."""
import re

from .base_handler import PolishBaseHandler, safe_replacement

#: One dialing group. Polish numbers are written in 2- and 3-digit groups
#: ("500 123 456" mobile, "22 123 45 67" landline); a 4-digit group is not
#: a Polish dialing shape and is refused by the trailing guard.
_GROUP = r"\d{2,3}"
#: Groups AFTER the first one. Five groups total is already longer than
#: any Polish phone number, so both tails cap at four.
#: - after a word cue, two more groups are enough ("tel. 500 123 456");
#: - after "+", THREE more are required, because the country code is not
#:   part of the national number: a Polish number is nine digits, so
#:   "+48 500 123 456" is a phone number while "+48 500 123" is a signed
#:   amount ("Wzrost +48 500 123 zł") and must stay one.
_TAIL = rf"(?:[ \u00A0]{_GROUP}){{2,4}}"
_INTL_TAIL = rf"(?:[ \u00A0]{_GROUP}){{3,4}}"
#: Words that introduce a phone number and nothing else — no amount, no
#: measurement, no year is ever written after them. "tel." and "kom." are
#: the standard Polish abbreviations; "kom" needs its period because the
#: bare letters are too short to be a reliable cue.
_CUE_WORDS = r"telefon(?:\w{1,3})?|tel|kom\.|faks|fax|infolinia"
#: The number must END here: no fourth digit in the last group, no decimal
#: tail ("...456,78" is an amount), no sixth group.
_END = r"(?!\d)(?![.,]\d)(?![ \u00A0]\d)"


class PolishPhoneHandler(PolishBaseHandler):
    """
    Reads a phone number group by group, cancelling the space-grouped
    thousands reading for that span only.

    Polish groups thousands with a space ("35 000" = thirty-five thousand,
    see ``PolishBaseHandler.space_grouped_thousands``) and writes national
    phone numbers in the SAME shape ("500 123 456"), so the number handler
    fuses a phone number into one huge amount:
    "500 123 456" -> "pięćset milionów sto dwadzieścia trzy tysiące
    czterysta pięćdziesiąt sześć". A written phone number and a written
    grouped amount are literally the same string, so nothing inside the
    digits can separate them — only an explicit CUE outside them can:

    - a phone-marker word right before the number ("tel.", "telefon",
      "kom.", "faks", "infolinia"), or
    - the international dialing prefix ("+48 500 123 456").

    Both are absolute: no Polish text writes an amount after "tel.", and
    "+" plus a country code plus a full nine-digit national number is not
    an amount either — a signed amount reaches at most "+48 500 123 zł",
    one group short, and is left alone. The handler therefore NEVER fires
    on bare digits, which is the point: a heuristic that guessed from the
    digit shape alone would break "1 234 567 zł".

    Cued output matches what the dash-written form already produced, i.e.
    one cardinal per group, which is how Poles dictate a number:
    "tel. 500 123 456" -> "tel. pięćset sto dwadzieścia trzy czterysta
    pięćdziesiąt sześć" (compare "tel. 500-123-456", unchanged).
    A group with a leading zero is spelled digit by digit ("022" -> "zero
    dwa dwa"), because its cardinal would drop the zero.

    Runs FIRST among the value handlers: the currency, measurement, year
    and number handlers must not have eaten part of the number yet.

    Known limitation (documented in the grammar backlog): an UNCUED
    national number ("Zadzwoń pod 500 123 456") still reads as a grouped
    amount. That is the accepted, inherent cost of
    ``space_grouped_thousands`` — the two forms are indistinguishable
    without a cue.
    """

    #: The "+" is only a dialing prefix where a number may START, so what
    #: precedes it is allowlisted (start of text, whitespace, opening
    #: punctuation) — never a digit, which would make it addition.
    pattern = re.compile(
        r"(?:(?<=^)|(?<=[\s(\[:;]))"
        rf"\+(?P<pbody>\d{{1,3}}{_INTL_TAIL}){_END}"
        r"|"
        rf"(?P<cue>\b(?:{_CUE_WORDS})\.?[ \u00A0]*:?[ \u00A0]*)"
        rf"(?P<cbody>{_GROUP}{_TAIL}){_END}",
        re.IGNORECASE,
    )

    @safe_replacement
    def _replace(
        self, pbody: str | None, cue: str | None, cbody: str | None
    ) -> str:
        if pbody is not None:
            return f"plus {self._speak(pbody)}"
        return f"{cue or ''}{self._speak(cbody or '')}"

    def _speak(self, body: str) -> str:
        """"500 123 456" -> "pięćset sto dwadzieścia trzy czterysta
        pięćdziesiąt sześć" (one cardinal per dialing group)."""
        return " ".join(
            self._speak_group(g) for g in body.replace("\u00A0", " ").split()
        )

    def _speak_group(self, group: str) -> str:
        """One dialing group as words; a leading zero forces digit spelling."""
        if group.startswith("0"):
            return self._spell_digits(group)
        return self._to_cardinal(int(group))
