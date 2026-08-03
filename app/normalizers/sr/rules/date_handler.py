import re

from .base_handler import SerbianBaseHandler, safe_replacement
from .year_handler import SerbianYearHandler

_MONTH_NAMES = {
    "januara": 1, "februara": 2, "marta": 3, "aprila": 4,
    "maja": 5, "juna": 6, "jula": 7, "avgusta": 8,
    "septembra": 9, "oktobra": 10, "novembra": 11, "decembra": 12,
    "januar": 1, "februar": 2, "mart": 3, "april": 4,
    "maj": 5, "jun": 6, "jul": 7, "avgust": 8,
    "septembar": 9, "oktobar": 10, "novembar": 11, "decembar": 12,
}


class SerbianDateHandler(SerbianBaseHandler):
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
        # The year of a date is a genitive ordinal ("dve hiljade dvadeset
        # TREĆE"). Delegated to the year handler so a date and a bare year
        # can never disagree — mapping the last word of the num2words
        # cardinal used to leave round hundreds and thousands uninflected
        # ("15.03.2100." -> "... dve hiljade sto", "15.03.5000." -> "...
        # pet hiljada").
        self._years = SerbianYearHandler()

    def _apply(self, text: str) -> str:
        text = self.pattern_mid_sent.sub(self._replace_no_dot, text)
        text = self.pattern.sub(self._replace, text)
        return self.pattern_text_month.sub(self._replace_text_month, text)

    @safe_replacement
    def _replace(
        self, day_str: str, month_str: str, year_str: str, dot: str = ""
    ) -> str:
        # The captured dot is passed through verbatim: a date written WITHOUT
        # its ordinal period ("15.03.2023 u Beogradu") must not gain a period
        # mid-sentence, while "15.03.2023." at end of text keeps its one.
        return self._render(day_str, month_str, year_str) + dot

    @safe_replacement
    def _replace_no_dot(self, day_str: str, month_str: str, year_str: str) -> str:
        """Same as _replace but the ordinal period is dropped (mid-sentence)."""
        return self._render(day_str, month_str, year_str)

    def _render(self, day_str: str, month_str: str, year_str: str) -> str:
        """"12", "05", "2023" -> "dvanaestog maja dve hiljade dvadeset treće".

        Raises ValueError on an invalid date (callers are wrapped in
        ``@safe_replacement``, so the original text is kept)."""
        d, m, y = int(day_str), int(month_str), int(year_str)

        if not (1 <= m <= 12 and 1 <= d <= 31):
            raise ValueError(f"Invalid date: D={d}, M={m}")

        day_text = self._ordinals_gen.get(str(d))
        month_text = self._months_gen.get(str(m))

        if day_text is None or month_text is None:
            raise ValueError(f"Day '{d}' or month '{m}' out of range for lookup.")

        year_text = self._years.to_year_genitive(y)
        return f"{day_text} {month_text} {year_text}"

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
