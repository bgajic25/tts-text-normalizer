"""Maltese base handler — thin subclass of the shared common core.

num2words has NO Maltese support, so this module keeps the custom
Semitic-number-system converter (``_maltese_cardinal``: dual forms,
construct-state numerals, "-il" teens) and overrides ``_to_cardinal`` so
every shared helper (``_format_decimal``, ``_spell_digits``, the common
number/measurement/currency handlers) routes through it.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import MalteseBaseHandler, safe_replacement``.
"""
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = [
    "MalteseBaseHandler",
    "safe_replacement",
    "_maltese_cardinal",
    "scale_phrase",
]

_UNITS_STANDALONE = {
    0: "żero", 1: "wieħed", 2: "tnejn", 3: "tlieta", 4: "erbgħa",
    5: "ħamsa", 6: "sitta", 7: "sebgħa", 8: "tmienja", 9: "disgħa",
}

_TEENS = {
    11: "ħdax", 12: "tnax", 13: "tlettax", 14: "erbatax",
    15: "ħmistax", 16: "sittax", 17: "sbatax", 18: "tmintax", 19: "dsatax",
}

_TENS = {
    1: "għaxra", 2: "għoxrin", 3: "tletin", 4: "erbgħin", 5: "ħamsin",
    6: "sittin", 7: "sebgħin", 8: "tmenin", 9: "disgħin",
}

_HUNDREDS = {
    1: "mija", 2: "mitejn",
    3: "tliet mija", 4: "erba' mija", 5: "ħames mija",
    6: "sitt mija", 7: "seba' mija", 8: "tminn mija", 9: "disa' mija",
}

#: Construct forms of the hundreds, used when the hundred DIRECTLY
#: precedes a counted noun ("mitt elf", "tliet mitt miljun"). In
#: compounds the hundred is no longer adjacent to the noun, so the
#: standalone form stays ("mija u ħdax-il miljun").
_HUNDREDS_CONSTRUCT = {
    1: "mitt", 2: "mitejn",
    3: "tliet mitt", 4: "erba' mitt", 5: "ħames mitt",
    6: "sitt mitt", 7: "seba' mitt", 8: "tminn mitt", 9: "disa' mitt",
}

#: -t construct forms of 3-10, used ONLY before VOWEL-initial counted
#: nouns ("tlitt elef", "erbat ijiem").
_THOUSANDS_CONSTRUCT = {
    3: "tlitt", 4: "erbat", 5: "ħamest", 6: "sitt",
    7: "sebat", 8: "tmint", 9: "disat", 10: "għaxart",
}

#: Plain adnominal forms of 3-10, used before CONSONANT-initial counted
#: nouns ("tliet miljuni", "ħames kotba" — never "tlitt miljuni").
_ADNOMINAL = {
    3: "tliet", 4: "erba'", 5: "ħames", 6: "sitt",
    7: "seba'", 8: "tmien", 9: "disa'", 10: "għaxar",
}


def _maltese_under_hundred(n: int) -> str:
    """Convert 1-99 to Maltese."""
    if n <= 0:
        return ""
    if n <= 9:
        return _UNITS_STANDALONE[n]
    if n == 10:
        return _TENS[1]
    if 11 <= n <= 19:
        return _TEENS[n]
    tens = n // 10
    ones = n % 10
    if ones == 0:
        return _TENS[tens]
    return f"{_UNITS_STANDALONE[ones]} u {_TENS[tens]}"


def scale_phrase(
    count: int,
    singular: str,
    plural: str,
    dual: str,
    *,
    vowel_initial: bool = False,
) -> str:
    """Numeral + scale noun ("elf", "miljun", "biljun") with Maltese
    counted-noun agreement, which is the same for every scale word:

    - 1   -> the bare singular ("elf", "miljun");
    - 2   -> the dual ("elfejn", "żewġ miljuni");
    - 3-10 -> adnominal + PLURAL, in the -t construct before a
      vowel-initial noun ("tlitt elef") and plain otherwise
      ("tliet miljuni", never "tlitt miljuni");
    - 11-19 -> teen + "-il" + SINGULAR ("ħdax-il elf", "ħdax-il miljun");
    - 20-99 -> numeral + singular ("għoxrin miljun");
    - 100-900 -> the construct hundred + singular ("mitt miljun",
      "tliet mitt miljun", never "tliet mija miljun").

    In compounds the TAIL governs agreement, so the phrase recurses on
    the part after "u" ("mija u ħdax-il miljun", "mija u tlitt elef").
    """
    if count <= 0:  # only reachable from the currency scale path ("€0 miljuni")
        return f"{_maltese_cardinal(count)} {singular}"
    if count == 1:
        return singular
    if count == 2:
        return dual
    if 3 <= count <= 10:
        adnominal = _THOUSANDS_CONSTRUCT if vowel_initial else _ADNOMINAL
        return f"{adnominal[count]} {plural}"
    if 11 <= count <= 19:
        return f"{_TEENS[count]}-il {singular}"
    if count <= 99:
        return f"{_maltese_under_hundred(count)} {singular}"
    if count <= 999:
        hundreds, rest = divmod(count, 100)
        if rest == 0:
            return f"{_HUNDREDS_CONSTRUCT[hundreds]} {singular}"
        if 3 <= rest <= 19:
            tail = scale_phrase(
                rest, singular, plural, dual, vowel_initial=vowel_initial
            )
        else:
            # 1, 2 and 20-99 keep their standalone numeral: a bare
            # singular or a fused dual ("elfejn") after "u" would read
            # as a scale of its own, not as the tail of the hundred.
            tail = f"{_maltese_under_hundred(rest)} {singular}"
        return f"{_HUNDREDS[hundreds]} u {tail}"
    return f"{_maltese_cardinal(count)} {singular}"


def _maltese_cardinal(n: int) -> str:
    """Convert integer to Maltese cardinal words.

    The negative branch is a PROGRAMMATIC safety net only (``_to_cardinal``
    must be total over ints) — it is unreachable from text, so it cannot
    double-apply with MalteseSignHandler and produce "minus minus": every
    handler pattern captures digits only, so ``_parse_amount`` never sees a
    sign, and the sign handler has already turned it into the WORD "minus"
    before any of them runs.
    """
    if n == 0:
        return "żero"
    if n < 0:
        return "minus " + _maltese_cardinal(-n)

    parts = []

    # Billions
    if n >= 1_000_000_000:
        billions, n = divmod(n, 1_000_000_000)
        parts.append(scale_phrase(billions, "biljun", "biljuni", "żewġ biljuni"))

    # Millions
    if n >= 1_000_000:
        millions, n = divmod(n, 1_000_000)
        parts.append(scale_phrase(millions, "miljun", "miljuni", "żewġ miljuni"))

    # Thousands ("elef" is vowel-initial: "tlitt elef", not "tliet elef")
    if n >= 1000:
        thousands, n = divmod(n, 1000)
        parts.append(
            scale_phrase(thousands, "elf", "elef", "elfejn", vowel_initial=True)
        )

    # Hundreds
    if n >= 100:
        hundreds = n // 100
        n %= 100
        parts.append(_HUNDREDS[hundreds])

    # Tens and units (1-99)
    if n > 0:
        parts.append(_maltese_under_hundred(n))

    return " u ".join(parts)


class MalteseBaseHandler(LanguageBaseHandler):
    """
    Base class for all Maltese normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "mt"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "virgola"

    def _to_cardinal(self, n: int) -> str:
        """Maltese cardinal (custom converter — no num2words support)."""
        return _maltese_cardinal(n)
