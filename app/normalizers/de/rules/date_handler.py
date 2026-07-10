import re

from .base_handler import GermanBaseHandler, safe_replacement

_MONTH_NAMES_DE = {
    "januar": 1, "februar": 2, "märz": 3, "april": 4,
    "mai": 5, "juni": 6, "juli": 7, "august": 8,
    "september": 9, "oktober": 10, "november": 11, "dezember": 12,
}


class GermanDateHandler(GermanBaseHandler):
    """Normalizes dates in DD.MM.YYYY. format and DD. Monat format (EU standard)."""

    pattern = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})(\.?)(?=\s|$|[^\d])")
    pattern_text_month = re.compile(
        r"\b(\d{1,2})\.\s*("
        + "|".join(_MONTH_NAMES_DE.keys())
        + r")(?:\s+(\d{4}))?\b",
        re.IGNORECASE,
    )

    def __init__(self) -> None:
        self._months = self._load_json_data("months.json")
        self._ordinals = self._load_json_data("ordinals.json")

    def handle(self, text: str) -> str:
        text = self.pattern_text_month.sub(self._replace_text_month, text)
        # super().handle applies the numeric `pattern` and passes the text on.
        return super().handle(text)

    @safe_replacement
    def _replace(
        self, day_str: str, month_str: str, year_str: str, _dot: str = ""
    ) -> str:
        d, m, y = int(day_str), int(month_str), int(year_str)

        if not (1 <= m <= 12 and 1 <= d <= 31):
            raise ValueError(f"Invalid date: D={d}, M={m}")

        day_text = self._ordinals.get(str(d))
        month_text = self._months.get(str(m))

        if day_text is None or month_text is None:
            raise ValueError(f"Day '{d}' or month '{m}' out of range for lookup.")

        year_text = self._year_to_text(y)

        return f"{day_text} {month_text} {year_text}{_dot}"

    def _year_to_text(self, year: int) -> str:
        """German year reading: 1100-1999 are spoken in hundreds
        ("neunzehnhundertdrei", not "eintausendneunhundertdrei");
        all other years are plain cardinals."""
        if 1100 <= year <= 1999:
            hundreds_text = self._to_cardinal(year // 100)
            remainder = year % 100
            if remainder == 0:
                return f"{hundreds_text}hundert"
            return f"{hundreds_text}hundert{self._to_cardinal(remainder)}"
        return self._to_cardinal(year)

    def _replace_text_month(self, match: re.Match[str]) -> str:
        try:
            day_str = match.group(1)
            month_str = match.group(2).lower()
            year_str = match.group(3)
            d = int(day_str)
            if not (1 <= d <= 31):
                return match.group(0)
            day_text = self._ordinals.get(str(d))
            if day_text is None:
                return match.group(0)
            month_num = _MONTH_NAMES_DE.get(month_str)
            month_text = (
                self._months.get(str(month_num)) if month_num else match.group(2)
            )
            if year_str:
                return f"{day_text} {month_text} {self._year_to_text(int(year_str))}"
            return f"{day_text} {month_text}"
        except Exception:
            return match.group(0)
