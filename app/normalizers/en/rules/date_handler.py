import re

from num2words import num2words

from .base_handler import EnglishBaseHandler, safe_replacement

_EN_MONTH_NAMES = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}

_MONTH_ALTERNATION = "|".join(_EN_MONTH_NAMES.keys())


class EnglishDateHandler(EnglishBaseHandler):
    """
    Normalizes dates into "the {ordinal} of {Month} [{year}]".

    Supported formats:
    - Numeric: 25.12.2023, 25/12/2023
      -> "the twenty-fifth of December two thousand and twenty-three"
      NOTE (documented project decision): numeric dates are interpreted
      DAY-FIRST (D.M.YYYY / D/M/YYYY). "12.05.2023" is the twelfth of May,
      NOT December fifth.
    - Text, day first: "25 December 2023", "1 January"
    - Text, US style: "December 25, 2023", "December 25th, 2023",
      "December 25"
    """

    pattern = re.compile(r"\b(\d{1,2})[\./](\d{1,2})[\./](\d{4})\.?\b")
    pattern_text = re.compile(
        rf"\b(\d{{1,2}})\s+({_MONTH_ALTERNATION})(?:\s+(\d{{4}}))?\b",
        re.IGNORECASE,
    )
    pattern_text_us = re.compile(
        rf"\b({_MONTH_ALTERNATION})\s+(\d{{1,2}})(?:st|nd|rd|th)?"
        rf"(?:(?:,\s*|\s+)(\d{{4}}))?\b",
        re.IGNORECASE,
    )

    def __init__(self) -> None:
        self._months = self._load_json_data("months.json")
        self._ordinals = self._load_json_data("ordinals.json")

    def handle(self, text: str) -> str:
        text = self.pattern_text.sub(self._replace_text, text)
        text = self.pattern_text_us.sub(self._replace_text_us, text)
        # super().handle applies the numeric `pattern` and passes the text on.
        return super().handle(text)

    def _spoken_date(
        self, day: int, month_num: int | None, year_str: str | None
    ) -> str | None:
        """Builds "the {ordinal} of {Month} [{year}]" or None if unmappable."""
        if not (1 <= day <= 31):
            return None
        day_text = self._ordinals.get(str(day))
        month_text = self._months.get(str(month_num)) if month_num else None
        if day_text is None or month_text is None:
            return None
        parts = [f"the {day_text} of {month_text}"]
        if year_str:
            parts.append(num2words(int(year_str), lang="en"))
        return " ".join(parts)

    def _replace_text(self, match: re.Match[str]) -> str:
        """"25 December 2023" -> "the twenty-fifth of December ..."."""
        try:
            d = int(match.group(1))
            month_num = _EN_MONTH_NAMES.get(match.group(2).lower())
            result = self._spoken_date(d, month_num, match.group(3))
            return result if result is not None else match.group(0)
        except Exception:
            return match.group(0)

    def _replace_text_us(self, match: re.Match[str]) -> str:
        """"December 25, 2023" -> "the twenty-fifth of December ..."."""
        try:
            month_num = _EN_MONTH_NAMES.get(match.group(1).lower())
            d = int(match.group(2))
            result = self._spoken_date(d, month_num, match.group(3))
            return result if result is not None else match.group(0)
        except Exception:
            return match.group(0)

    @safe_replacement
    def _replace(self, day_str: str, month_str: str, year_str: str) -> str:
        """Numeric D.M.YYYY / D/M/YYYY (day-first — see class docstring)."""
        d, m = int(day_str), int(month_str)

        if not (1 <= m <= 12 and 1 <= d <= 31):
            raise ValueError(f"Invalid date: D={d}, M={m}")

        result = self._spoken_date(d, m, year_str)
        if result is None:
            raise ValueError(f"Day '{d}' or month '{m}' out of range for lookup.")
        return result
