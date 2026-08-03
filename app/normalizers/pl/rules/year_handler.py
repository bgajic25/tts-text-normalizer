import re

from num2words import num2words

from .base_handler import PolishBaseHandler

# A digit run that is part of a space-grouped thousand ("35 000", "806 341",
# "1 000 000") is never a year: Polish groups thousands that way (see
# ``space_grouped_thousands``), and this handler runs BEFORE the number handler
# that reads the whole group. Without the guard the group was split — "35 000"
# came out as "trzydzieści pięć zero" and "1 000 000" as "jeden zero zero".
# Both ends must be refused, or the surviving one still splits the group: a
# 3-digit TAIL after "<digit><space>", and a 3-digit HEAD before "<space><3
# digits>". A 4-digit head ("1999 2000", "555 1234") is not a grouping shape,
# so real years and phone numbers keep their reading.
# Only the BARE rules need this: a year is never written with a thousands
# separator, so the rules anchored on "roku"/"r." keep matching whatever
# precedes them.
_NOT_GROUPED_THOUSANDS = (
    r"(?!(?<=\d[ \u00A0])\d{3}(?!\d))"
    r"(?!\d{3}[ \u00A0]\d{3}(?!\d))"
)


class PolishYearHandler(PolishBaseHandler):
    """
    Normalizes standalone years into declined Polish ordinals:
    - "w 2023 roku" -> locative  ("w dwa tysiące dwudziestym trzecim roku")
    - "2023 roku" / "2023 r." / "2023." -> genitive
      ("dwa tysiące dwudziestego trzeciego roku")
    - bare "2023" -> cardinal

    Case conversion uses the shared ``_ordinal_to_genitive`` /
    ``_ordinal_to_locative`` helpers on PolishBaseHandler.
    """

    def _apply(self, text: str) -> str:
        # "w 2023 roku" / "W 2023 roku" -> ordinal locative + "roku"
        text = re.sub(
            r"\b([wW])\s+(\d{3,4})\s+roku\b",
            lambda m: m.group(1) + " " + self._replace_locative(m.group(2)),
            text,
        )
        # "2023 roku" -> ordinal genitive + "roku"
        text = re.sub(
            r"\b(\d{3,4})\s+roku\b",
            lambda m: self._replace_genitive(m.group(1)),
            text,
        )
        # "2023 r." -> ordinal genitive + "roku"
        text = re.sub(
            r"\b(\d{3,4})\s+r\.",
            lambda m: self._replace_genitive_abbrev(m.group(1)),
            text,
        )
        # "YYYY." mid-sentence -> ordinal genitive without period
        text = re.sub(
            r"\b" + _NOT_GROUPED_THOUSANDS +
            r"(\d{3,4})\.(?!\s*rok)(?!\d)(?=\s)",
            lambda m: self._replace_genitive_bare(m.group(1)),
            text,
        )
        # "YYYY." end -> ordinal genitive with period
        text = re.sub(
            r"\b" + _NOT_GROUPED_THOUSANDS +
            r"(\d{3,4})\.(?!\s*rok)(?!\d)",
            lambda m: self._replace_genitive_bare(m.group(1)) + ".",
            text,
        )
        # Bare "YYYY" -> cardinal
        text = re.sub(
            r"(?<![\d.])" + _NOT_GROUPED_THOUSANDS +
            r"(\d{3,4})(?!\.)(?!\d)(?![°%])(?![.,]\d)\b",
            lambda m: self._replace_cardinal(m.group(1)),
            text,
        )
        return text

    def _replace_genitive(self, year_str: str) -> str:
        try:
            y = int(year_str)
            ordinal = num2words(y, lang="pl", to="ordinal")
            return f"{self._ordinal_to_genitive(ordinal)} roku"
        except Exception:
            return f"{year_str} roku"

    def _replace_genitive_abbrev(self, year_str: str) -> str:
        try:
            y = int(year_str)
            ordinal = num2words(y, lang="pl", to="ordinal")
            return f"{self._ordinal_to_genitive(ordinal)} roku"
        except Exception:
            return f"{year_str} r."

    def _replace_locative(self, year_str: str) -> str:
        try:
            y = int(year_str)
            ordinal = num2words(y, lang="pl", to="ordinal")
            return f"{self._ordinal_to_locative(ordinal)} roku"
        except Exception:
            return f"{year_str} roku"

    def _replace_genitive_bare(self, year_str: str) -> str:
        try:
            y = int(year_str)
            ordinal = num2words(y, lang="pl", to="ordinal")
            return self._ordinal_to_genitive(ordinal)
        except Exception:
            return year_str

    def _replace_cardinal(self, year_str: str) -> str:
        try:
            return str(num2words(int(year_str), lang="pl"))
        except Exception:
            return year_str
