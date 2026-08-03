import re

from .base_handler import CroatianBaseHandler, safe_replacement

_MONTH_NAMES = {
    "siječnja": 1, "veljače": 2, "ožujka": 3, "travnja": 4,
    "svibnja": 5, "lipnja": 6, "srpnja": 7, "kolovoza": 8,
    "rujna": 9, "listopada": 10, "studenog": 11, "prosinca": 12,
    "siječanj": 1, "veljača": 2, "ožujak": 3, "travanj": 4,
    "svibanj": 5, "lipanj": 6, "srpanj": 7, "kolovoz": 8,
    "rujan": 9, "listopad": 10, "studeni": 11, "prosinac": 12,
}


class CroatianDateHandler(CroatianBaseHandler):
    """Normalizes dates in DD.MM.YYYY. format and DD. Month format."""
    pattern = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})(\.?)(?=\s|$|[^\d])")
    pattern_mid_sent = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\.(?=\s)")
    pattern_text_month = re.compile(
        r"\b(\d{1,2})\.\s*(" + "|".join(_MONTH_NAMES.keys()) + r")\b",
        re.IGNORECASE
    )

    def __init__(self) -> None:
        self._months_gen = self._load_json_data("months.json")
        self._ordinals_gen = self._load_json_data("ordinals.json")

    def _date_words(self, day_str: str, month_str: str, year_str: str) -> str:
        """"12.05.2023" -> "dvanaestog svibnja dvije tisuće dvadeset treće".

        The year is the genitive ordinal, built by the same engine the year
        handler uses for "2023. godine" — the two must agree. Rolling our own
        cardinal-to-ordinal word swap here is what made "1.1.2100." read as
        the cardinal "dvije tisuće sto" and "1.1.3000." as "tri tisuće".
        """
        d, m, y = int(day_str), int(month_str), int(year_str)
        if not (1 <= m <= 12 and 1 <= d <= 31):
            raise ValueError(f"Invalid date: D={d}, M={m}")

        day_text = self._ordinals_gen.get(str(d))
        month_text = self._months_gen.get(str(m))
        if day_text is None or month_text is None:
            raise ValueError(f"Day '{d}' or month '{m}' out of range for lookup.")

        return f"{day_text} {month_text} {self._to_year_genitive(y)}"

    @safe_replacement
    def _replace(
        self, day_str: str, month_str: str, year_str: str, _dot: str = ""
    ) -> str:
        return f"{self._date_words(day_str, month_str, year_str)}."

    @safe_replacement
    def _replace_no_dot(self, day_str: str, month_str: str, year_str: str) -> str:
        """Same as _replace but without the trailing period (mid-sentence)."""
        return self._date_words(day_str, month_str, year_str)

    def _apply(self, text: str) -> str:
        text = self.pattern_mid_sent.sub(self._replace_no_dot, text)
        text = self.pattern.sub(self._replace, text)
        return self.pattern_text_month.sub(self._replace_text_month, text)

    def _replace_text_month(self, match: re.Match[str]) -> str:
        try:
            day_str = match.group(1)
            month_str = match.group(2).lower()
            d = int(day_str)
            if not (1 <= d <= 31):
                return match.group(0)
            day_text = self._ordinals_gen.get(str(d))
            if day_text is None:
                return match.group(0)
            month_num = _MONTH_NAMES.get(month_str)
            month_text = (
                self._months_gen.get(str(month_num)) if month_num else month_str
            )
            return f"{day_text} {month_text}"
        except Exception:
            return match.group(0)
