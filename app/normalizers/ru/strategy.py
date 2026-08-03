import re

from app.normalizers.base import ChainNormalizerStrategy
from app.normalizers.common.text_preclean_handler import TextPreCleanHandler
from app.normalizers.common.tts_cleanup_handler import TTSCleanupHandler

from .rules.currency_handler import RussianCurrencyHandler
from .rules.date_handler import RussianDateHandler
from .rules.dictionary_handler import RussianDictionaryHandler
from .rules.measurement_handler import RussianMeasurementHandler
from .rules.multiplication_handler import RussianMultiplicationHandler
from .rules.number_handler import RussianNumberHandler
from .rules.range_handler import BOUND_MARKER, INSTR_MARKER, RussianRangeHandler
from .rules.sign_handler import RussianSignHandler
from .rules.year_handler import RussianYearHandler

# --- Post-chain agreement fixes (need whole-sentence context) ---------------

# Genitive forms of every cardinal word num2words emits for 0-9999. Used to
# repair case in "от/с ... до ..." ranges: RussianRangeHandler keeps the
# numbers as digits (so units and years still verbalize), which means the
# chain emits nominative cardinals where от/до/с demand the genitive
# ("от ноль до сто" -> "от нуля до ста").
_GENITIVE_CARDINALS = {
    "ноль": "нуля", "один": "одного", "одна": "одной", "два": "двух",
    "две": "двух", "три": "трёх", "четыре": "четырёх", "пять": "пяти",
    "шесть": "шести", "семь": "семи", "восемь": "восьми",
    "девять": "девяти", "десять": "десяти", "одиннадцать": "одиннадцати",
    "двенадцать": "двенадцати", "тринадцать": "тринадцати",
    "четырнадцать": "четырнадцати", "пятнадцать": "пятнадцати",
    "шестнадцать": "шестнадцати", "семнадцать": "семнадцати",
    "восемнадцать": "восемнадцати", "девятнадцать": "девятнадцати",
    "двадцать": "двадцати", "тридцать": "тридцати", "сорок": "сорока",
    "пятьдесят": "пятидесяти", "шестьдесят": "шестидесяти",
    "семьдесят": "семидесяти", "восемьдесят": "восьмидесяти",
    "девяносто": "девяноста", "сто": "ста", "двести": "двухсот",
    "триста": "трёхсот", "четыреста": "четырёхсот", "пятьсот": "пятисот",
    "шестьсот": "шестисот", "семьсот": "семисот", "восемьсот": "восьмисот",
    "девятьсот": "девятисот", "тысяча": "тысячи", "тысячи": "тысяч",
}

# Instrumental forms, for "между X и Y" ranges: между governs the
# instrumental, not the genitive ("между десятью и двадцатью"). "тысяч" is
# in here although the genitive table has no use for it — the genitive
# plural of "тысяча" IS "тысяч", so "от пяти тысяч" needs no rewrite, while
# the instrumental "пятью тысячами" does.
_INSTRUMENTAL_CARDINALS = {
    "ноль": "нулём", "один": "одним", "одна": "одной", "два": "двумя",
    "две": "двумя", "три": "тремя", "четыре": "четырьмя", "пять": "пятью",
    "шесть": "шестью", "семь": "семью", "восемь": "восемью",
    "девять": "девятью", "десять": "десятью", "одиннадцать": "одиннадцатью",
    "двенадцать": "двенадцатью", "тринадцать": "тринадцатью",
    "четырнадцать": "четырнадцатью", "пятнадцать": "пятнадцатью",
    "шестнадцать": "шестнадцатью", "семнадцать": "семнадцатью",
    "восемнадцать": "восемнадцатью", "девятнадцать": "девятнадцатью",
    "двадцать": "двадцатью", "тридцать": "тридцатью", "сорок": "сорока",
    "пятьдесят": "пятьюдесятью", "шестьдесят": "шестьюдесятью",
    "семьдесят": "семьюдесятью", "восемьдесят": "восемьюдесятью",
    "девяносто": "девяноста", "сто": "ста", "двести": "двумястами",
    "триста": "тремястами", "четыреста": "четырьмястами",
    "пятьсот": "пятьюстами", "шестьсот": "шестьюстами",
    "семьсот": "семьюстами", "восемьсот": "восемьюстами",
    "девятьсот": "девятьюстами", "тысяча": "тысячей", "тысячи": "тысячами",
    "тысяч": "тысячами",
}

# The sign handler speaks a leading "-" as the word "минус" BEFORE these
# passes run, so a negative bound arrives as "минус пятнадцать". "минус" is
# not a cardinal, and without this opt-in it broke the cardinal run in two,
# leaving the number nominative ("от минус пятнадцать до минус десять"
# instead of "от минус пятнадцати до минус десяти"). It is indeclinable, so
# it simply rides along inside the bound and the cardinal behind it inflects.
_MINUS = r"(?:минус[^\S\n]+)?"

_CARDINAL = "|".join(sorted(_GENITIVE_CARDINALS, key=len, reverse=True))
_INSTR_CARDINAL = "|".join(sorted(_INSTRUMENTAL_CARDINALS, key=len, reverse=True))
# ONLY the bounds RussianRangeHandler marked are inflected. Matching
# "от/до + cardinal words" in the finished text instead would also rewrite
# compound ordinals, whose leading components are spelled with those same
# cardinal words ("до тысяча девятьсот сорок первого года" is correct
# Russian — only the LAST component inflects), and hand-written text that
# is already in the genitive ("до тысячи метров" -> "до тысяч метров"),
# which would also make normalization non-idempotent.
_MARKED_BOUND = re.compile(
    rf"{BOUND_MARKER}(?P<n>{_MINUS}(?:(?:{_CARDINAL})[^\S\n]+)*(?:{_CARDINAL}))\b",
    re.IGNORECASE,
)

# The same bounds when the opener was "между", which governs the
# instrumental instead ("между десятью и двадцатью"). Separate marker,
# separate table; everything else is identical to _MARKED_BOUND.
_MARKED_INSTR = re.compile(
    rf"{INSTR_MARKER}(?P<n>{_MINUS}"
    rf"(?:(?:{_INSTR_CARDINAL})[^\S\n]+)*(?:{_INSTR_CARDINAL}))\b",
    re.IGNORECASE,
)

# Ranges written out in words ("от 2 до 5 минут") carry no marker, so the
# full "от/с <cardinals> до <cardinals>" shape is inflected too. This shape
# is narrow enough to be safe: a LONE "до <cardinal>" is deliberately not
# touched, because it also occurs inside compound ordinals the year/date
# handlers already inflected ("до тысяча девятьсот сорок первого года").
# [^\S\n] keeps the match on one line — TTSCleanupHandler preserves
# paragraph breaks and re-joining on spaces would destroy them.
_RANGE_GENITIVE = re.compile(
    rf"\b(?P<prep>от|с)[^\S\n]+"
    rf"(?P<a>{_MINUS}(?:(?:{_CARDINAL})[^\S\n]+)*(?:{_CARDINAL}))"
    rf"[^\S\n]+до[^\S\n]+"
    rf"(?P<b>{_MINUS}(?:(?:{_CARDINAL})[^\S\n]+)*(?:{_CARDINAL}))\b"
    rf"(?![^\S\n]+запятая)",
    re.IGNORECASE,
)

# Feminine agreement for time nouns: the chain emits masculine cardinals
# ("два", "один"), but секунда/минута/миллисекунда need "две"/"одна".
# Decimal quantities take the genitive singular ("2,6 секунды"), whole ones
# any of the three forms — [аы] covers the two that show agreement.
_FEM_NOUN = r"секунд[аы]|минут[аы]|миллисекунд[аы]"
_DIGIT_WORD = r"ноль|одна|один|две|два|три|четыре|пять|шесть|семь|восемь|девять"
_FEMININE = {"один": "одна", "два": "две"}
# Numeral word directly before the noun: "двадцать два секунды".
_FEM_DIRECT = re.compile(rf"\b(один|два)(\s+(?:{_FEM_NOUN}))\b")
# Digit words of a decimal chain before the noun: "запятая два пять секунды".
_FEM_CHAIN = re.compile(
    rf"\bзапятая((?:\s+(?:{_DIGIT_WORD}))+\s+(?:{_FEM_NOUN}))\b"
)
# Whole part before "запятая": "два запятая шесть секунды".
_FEM_WHOLE = re.compile(
    rf"\b(один|два)(\s+запятая(?:\s+(?:{_DIGIT_WORD}))+\s+(?:{_FEM_NOUN}))\b"
)


def _inflect(words: str, forms: dict[str, str]) -> str:
    """Swaps every cardinal in ``words`` for its ``forms`` entry; anything
    else (the indeclinable "минус") passes through untouched."""
    return " ".join(forms.get(w.lower(), w) for w in words.split())


def _genitive(words: str) -> str:
    return _inflect(words, _GENITIVE_CARDINALS)


def _bound_to_genitive(match: re.Match[str]) -> str:
    return _genitive(match.group("n"))


def _bound_to_instrumental(match: re.Match[str]) -> str:
    return _inflect(match.group("n"), _INSTRUMENTAL_CARDINALS)


def _range_to_genitive(match: re.Match[str]) -> str:
    prep, a, b = match.group("prep"), match.group("a"), match.group("b")
    return f"{prep} {_genitive(a)} до {_genitive(b)}"


def _feminize_digits(match: re.Match[str]) -> str:
    chain = re.sub(
        r"\b(?:один|два)\b", lambda m: _FEMININE[m.group(0)], match.group(1)
    )
    return f"запятая{chain}"


class RussianNormalizerStrategy(ChainNormalizerStrategy):
    """Russian normalization chain (see ChainNormalizerStrategy for the
    ordering rules all chains follow)."""

    handlers = (
        TextPreCleanHandler,            # first: strip emojis/URLs before parsing
        RussianRangeHandler,            # "0-100" -> "от 0 до 100" before dashes die
        RussianSignHandler,             # after ranges: a range dash is never a sign
        RussianDateHandler,             # before numbers break dates
        RussianCurrencyHandler,
        RussianDictionaryHandler,
        RussianMultiplicationHandler,   # before RussianYearHandler eats ×-operands
        RussianMeasurementHandler,      # before RussianYearHandler eats "100 km/h"
        RussianYearHandler,             # year case inflection
        RussianNumberHandler,           # generic numbers last of the value handlers
        TTSCleanupHandler,              # last: dashes, markdown, quotes, spacing
    )

    def normalize(self, text: str) -> str:
        """Runs the chain, then applies the agreement fixes that need
        whole-sentence context: case for the range bounds this language's
        range handler marked (genitive after от/до/с, instrumental after
        между), and feminine gender (два/один -> две/одна) before feminine
        time nouns."""
        text = super().normalize(text)
        # Range bounds first (от/до govern the genitive, между the
        # instrumental), then gender: a feminine bound must still be
        # feminized after inflection.
        text = _MARKED_BOUND.sub(_bound_to_genitive, text)
        text = _MARKED_INSTR.sub(_bound_to_instrumental, text)
        text = _RANGE_GENITIVE.sub(_range_to_genitive, text)
        text = _FEM_DIRECT.sub(lambda m: _FEMININE[m.group(1)] + m.group(2), text)
        text = _FEM_CHAIN.sub(_feminize_digits, text)
        text = _FEM_WHOLE.sub(lambda m: _FEMININE[m.group(1)] + m.group(2), text)
        # Nothing may leak even if a bound was never verbalized.
        return text.replace(BOUND_MARKER, "").replace(INSTR_MARKER, "")
