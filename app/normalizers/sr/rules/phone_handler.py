"""Serbian phone numbers: cue-anchored, so dialing groups are not fused."""
import re

from .base_handler import SerbianBaseHandler, safe_replacement

#: A Serbian trunk-prefixed area/operator code: the national prefix "0"
#: plus two or three digits ("011" Belgrade, "064" mobile, "0800" toll
#: free). The leading zero is what makes this cue SAFE: Serbian groups
#: thousands with a space, but a grouped amount never starts a group with
#: a zero ("64 123 456", never "064 123 456"), so a leading-zero first
#: group cannot be an amount. Two digits after the zero is deliberately
#: the minimum — "01 03 2024" would otherwise read as a phone number.
_AREA = r"0\d{2,3}"
#: One dialing group after the first. Serbian numbers are written in 2- to
#: 4-digit groups ("064 123 456", "063 123 4567", "011 2345 678").
_GROUP = r"\d{2,4}"
#: Groups AFTER the first one: three or four groups in total is every
#: Serbian dialing shape, and one more is already too long.
_TAIL = rf"(?:[ \u00A0]{_GROUP}){{2,3}}"
#: Words that introduce a phone number and nothing else — no amount, no
#: measurement, no year is ever written after them. "tel."/"mob." are the
#: standard Serbian abbreviations; "mob" needs its period because the bare
#: letters are too short to be a reliable cue, while "tel" is safe bare
#: (``\b`` keeps it out of "hotel"). The ``\w{1,3}`` tail on "telefon"
#: covers the case endings ("telefona", "telefonu", "telefonom").
_CUE_WORDS = r"telefon(?:\w{1,3})?|tel|mob\.|mobilni|faks|fax"
#: The number must END here: no further digit, no decimal tail
#: ("...456,78" is an amount), no extra group.
_END = r"(?!\d)(?![.,]\d)(?![ \u00A0]\d)"
#: ...and it must START a number: never in the middle of a grouped amount.
#: Without this, "Duguje 1 011 234 567 dinara" would have its tail read as
#: a phone number.
_START = r"(?<!\d)(?<![.,])(?<!\d[ \u00A0])"


class SerbianPhoneHandler(SerbianBaseHandler):
    """
    Reads a phone number group by group, cancelling the space-grouped
    thousands reading for that span only.

    Serbian groups thousands with a space ("35 000" = thirty-five
    thousand, see ``SerbianBaseHandler.space_grouped_thousands``) and
    writes phone numbers in the SAME shape, so the number handler fuses a
    dialed number into one huge amount: "064 123 456" -> "šezdeset četiri
    miliona sto dvadeset tri hiljade četristo pedeset šest". Nothing
    inside an all-3-digit group run can separate the two readings, so this
    handler never guesses from digit shape alone — it fires only on a cue
    that an amount cannot carry:

    - the national trunk prefix "0" on the first group ("064 123 456",
      "011 123 456", "0800 100 200"). A written amount never has a
      leading zero, so this is a property of the number, not a guess;
    - a phone-marker word right before it ("tel.", "telefon", "mob.",
      "faks"), which covers numbers written without the trunk zero;
    - the international dialing prefix with a two-digit operator code
      ("+381 64 123 456"). The two-digit group is what keeps it apart
      from a signed grouped amount, whose groups are all exactly three
      digits ("+1 234 567 890" is left alone).

    Output is one cardinal per dialing group — how a Serbian speaker
    dictates a number, and the same grouping the dash-written form
    "064-123-456" already gets from the number handler. A group with a
    leading zero is spelled digit by digit ("064" -> "nula šest četiri"),
    because its cardinal would silently drop the zero (which is what the
    dash-written form, never reaching this handler, still does).

    Runs FIRST among the value handlers: the currency, measurement, year
    and number handlers must not have eaten part of the number yet.

    Known limitation (recorded in the grammar backlog): a number written
    without the trunk zero and without a cue ("Pozovite 64 123 456") still
    reads as a grouped amount. That is the accepted, inherent cost of
    ``space_grouped_thousands`` — that string IS an amount as well, and
    only context outside the digits can tell.
    """

    #: The "+" is only a dialing prefix where a number may START, so what
    #: precedes it is allowlisted (start of text, whitespace, opening
    #: punctuation) — never a digit, which would make it addition.
    pattern = re.compile(
        r"(?:(?<=^)|(?<=[\s(\[:;]))"
        rf"\+(?P<icc>\d{{1,3}})[ \u00A0](?P<ibody>\d{{2}}{_TAIL}){_END}"
        r"|"
        rf"{_START}(?P<tbody>{_AREA}{_TAIL}){_END}"
        r"|"
        rf"(?P<cue>\b(?:{_CUE_WORDS})\.?[ \u00A0]*:?[ \u00A0]*)"
        rf"(?P<cbody>\d{{2,4}}{_TAIL}){_END}",
        re.IGNORECASE,
    )

    @safe_replacement
    def _replace(
        self,
        icc: str | None,
        ibody: str | None,
        tbody: str | None,
        cue: str | None,
        cbody: str | None,
    ) -> str:
        if icc is not None:
            return f"plus {self._speak_group(icc)} {self._speak(ibody or '')}"
        if tbody is not None:
            return self._speak(tbody)
        return f"{cue or ''}{self._speak(cbody or '')}"

    def _speak(self, body: str) -> str:
        """"064 123 456" -> "nula šest četiri sto dvadeset tri četristo
        pedeset šest" (one cardinal per dialing group)."""
        return " ".join(
            self._speak_group(g) for g in body.replace("\u00A0", " ").split()
        )

    def _speak_group(self, group: str) -> str:
        """One dialing group as words; a leading zero forces digit spelling."""
        if group.startswith("0"):
            return self._spell_digits(group)
        return self._to_cardinal(int(group))
