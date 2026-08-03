import re

from num2words import num2words

from .base_handler import RussianBaseHandler

# A digit run that is part of a space-grouped thousand ("35 000", "101 202",
# "1 000 000") is never a year: Russian groups thousands that way (see
# ``space_grouped_thousands``), and this handler runs BEFORE the number
# handler that reads the whole group. Without the guard the group was split
# — "35 000" came out as "тридцать пять ноль" and "1 000,50" as
# "один ноль,пятьдесят".
# Both ends must be refused, or the surviving one still splits the group: a
# 3-digit TAIL after "<digit><space>", and a 3-digit HEAD before "<space><3
# digits>". A 4-digit head ("1999 2000") is not a grouping shape, so real
# years keep their reading.
# Only the BARE cardinal rule needs this: a year is never written with a
# thousands separator, so the rules anchored on "года"/"год"/"году" and on
# a preposition keep matching whatever precedes them.
_NOT_GROUPED_THOUSANDS = (
    r"(?!(?<=\d[ \u00A0])\d{3}(?!\d))"
    r"(?!\d{3}[ \u00A0]\d{3}(?!\d))"
)


class RussianYearHandler(RussianBaseHandler):
    """
    Normalizes years in Russian. Handles multiple cases:
    1. "2023 года" -> "две тысячи двадцать третьего года"
    2. "2023 год" -> "две тысячи двадцать третий год"
    3. "в 2023." -> "в две тысячи двадцать третьем." (implied "году";
       the period is ALWAYS kept — it is sentence punctuation)
    4. "с/со/до/после 2015." -> elliptical genitive ("с две тысячи
       пятнадцатого."), period kept
    5. "2023" -> "две тысячи двадцать три"

    Unlike Serbian/Croatian, Russian orthography does NOT mark ordinals
    with a trailing period, so a bare "YYYY." is deliberately left to the
    number handler: "Он набрал 1000. Это рекорд." must keep its sentence
    break and must not be read as an ordinal year.
    """

    #: Plausible years for the bare "<preposition> NNNN." reading. Outside
    #: this window the number is a quantity ("до 300." = "up to 300"), and
    #: reading it as an ordinal year ("до трёхсотого") would be wrong.
    _YEAR_MIN, _YEAR_MAX = 1000, 2199

    #: An optional range opener is consumed with the match so that the "до"
    #: of "от 100 до 200." is not mistaken for a year preposition: a range
    #: is left to the number handler (the strategy's post-pass fixes case).
    _PREPOSITION_YEAR = re.compile(
        r"(?P<range_start>\b(?:от|с|со)\s+\d{1,4}\s+)?"
        r"\b(?P<prep>с|со|до|после)\s+(?P<year>\d{3,4})\.(?!\d)",
        re.IGNORECASE,
    )

    def _replace_preposition_year(self, match: re.Match[str]) -> str:
        if match.group("range_start"):
            return match.group(0)  # "от 100 до 200." — a range, not a year
        year = int(match.group("year"))
        if not self._YEAR_MIN <= year <= self._YEAR_MAX:
            return match.group(0)  # a quantity, not a year
        genitive = self._replace_genitive_bare(match.group("year"))
        return f"{match.group('prep')} {genitive}."

    def _apply(self, text: str) -> str:
        text = re.sub(
            r"\b(\d{3,4})\s+года\b",
            lambda m: self._replace_genitive(m.group(1)),
            text
        )
        text = re.sub(
            r"\b(\d{3,4})\s+год\b",
            lambda m: self._replace_nominative_year(m.group(1)),
            text
        )
        text = re.sub(
            r"\b(\d{3,4})\s+году\b",
            lambda m: self._replace_prepositional(m.group(1)),
            text
        )
        # "2001. году" → "две тысячи первом году" (no period)
        text = re.sub(
            r"\b(\d{3,4})\.\s*году\b",
            lambda m: self._replace_prepositional(m.group(1)),
            text
        )
        # "в 2001." → prepositional (implied "году"), period kept: it is
        # sentence punctuation, never an ordinal marker in Russian.
        text = re.sub(
            r"\bв\s+(\d{3,4})\.(?!\d)",
            lambda m: "в " + self._replace_prepositional_bare(m.group(1)) + ".",
            text
        )
        # "с 2015." / "до 1999." / "после 2030." — genitive-governing
        # preposition before a bare year: elliptical genitive ordinal
        # (= "с 2015-го [года]"). Period kept, as above.
        text = self._PREPOSITION_YEAR.sub(self._replace_preposition_year, text)
        text = re.sub(
            r"(?<![\d.])" + _NOT_GROUPED_THOUSANDS +
            r"(\d{3,4})(?!\.)(?!\d)(?![°%])(?![.,]\d)\b",
            lambda m: self._replace_cardinal(m.group(1)),
            text
        )
        return text

    def _replace_genitive(self, year_str: str) -> str:
        try:
            year = int(year_str)
            return f"{self._to_year_genitive(year)} года"
        except Exception:
            return f"{year_str} года"

    def _replace_nominative_year(self, year_str: str) -> str:
        try:
            year = int(year_str)
            ordinal = num2words(year, lang="ru", to="ordinal")
            return f"{ordinal} год"
        except Exception:
            return f"{year_str} год"

    def _replace_genitive_bare(self, year_str: str) -> str:
        """Elliptical genitive year without a following noun ("с 2015-го")."""
        try:
            year = int(year_str)
            return self._to_year_genitive(year)
        except Exception:
            return year_str

    def _replace_prepositional(self, year_str: str) -> str:
        try:
            year = int(year_str)
            ordinal = num2words(year, lang="ru", to="ordinal")
            prep = self._ordinal_to_prepositional(ordinal)
            return f"{prep} году"
        except Exception:
            return f"{year_str} году"

    def _replace_prepositional_bare(self, year_str: str) -> str:
        try:
            year = int(year_str)
            ordinal = num2words(year, lang="ru", to="ordinal")
            return self._ordinal_to_prepositional(ordinal)
        except Exception:
            return year_str

    def _replace_cardinal(self, year_str: str) -> str:
        try:
            year = int(year_str)
            return str(num2words(year, lang="ru"))
        except Exception:
            return year_str

    def _to_year_genitive(self, y: int) -> str:
        ordinal = num2words(y, lang="ru", to="ordinal")
        return self._ordinal_to_genitive(ordinal)

    @staticmethod
    def _ordinal_to_prepositional(text: str) -> str:
        words = text.split()
        last = words[-1]
        if last == "третий":
            last = "третьем"
        elif last.endswith("ый") or last.endswith("ой"):
            last = last[:-2] + "ом"
        elif last.endswith("ий"):
            last = last[:-2] + "ем"
        words[-1] = last
        return " ".join(words)

    @staticmethod
    def _ordinal_to_genitive(text: str) -> str:
        words = text.split()
        last = words[-1]
        if last == "третий":
            last = "третьего"
        elif last.endswith("ый") or last.endswith("ой"):
            last = last[:-2] + "ого"
        elif last.endswith("ий"):
            last = last[:-2] + "его"
        words[-1] = last
        return " ".join(words)
