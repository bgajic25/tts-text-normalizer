import re

from .base_handler import HungarianBaseHandler, safe_replacement

_MONTH_NAMES_HU = {
    "január": 1, "február": 2, "március": 3, "április": 4,
    "május": 5, "június": 6, "július": 7, "augusztus": 8,
    "szeptember": 9, "október": 10, "november": 11, "december": 12,
}


class HungarianDateHandler(HungarianBaseHandler):
    """
    Normalizes dates in DD.MM.YYYY., YYYY.MM.DD., and YYYY. Month DD-én formats.
    Examples:
    - 12.05.2023 → tizenkettedik május kétezer-huszonhárom
    - 1996.06.25. → ezerkilencszázkilencvenhat június huszonötödik
    - 1769. augusztus 15-én → ezerhétszázhatvankilenc augusztus tizenötödikén

    NOTE (documented current behavior): the day-first D.M.YYYY reading and
    the "day month year" output order are kept as-is on purpose.
    """

    # The numeric D.M.YYYY pattern is applied LAST via the base handler's
    # ``handle`` (it is the most permissive of the three).
    pattern = re.compile(r"\b(\d{1,2})[./](\d{1,2})[./](\d{4})\.?\b")
    pattern_ymd = re.compile(r"\b(\d{4})\.(\d{1,2})\.(\d{1,2})\.?\b(-\w+)?")
    pattern_y_month_d = re.compile(
        r"\b(\d{3,4})\.\s*("
        + "|".join(_MONTH_NAMES_HU.keys())
        + r")\s+(\d{1,2})(-\w+)?\b",
        re.IGNORECASE,
    )

    def __init__(self) -> None:
        self._months = self._load_json_data("months.json")
        self._ordinals = self._load_json_data("ordinals.json")

    def handle(self, text: str) -> str:
        text = self.pattern_ymd.sub(self._replace_ymd, text)
        text = self.pattern_y_month_d.sub(self._replace_y_month_d, text)
        # super().handle applies the numeric D.M.YYYY `pattern` and passes on.
        return super().handle(text)

    @safe_replacement
    def _replace(self, day_str: str, month_str: str, year_str: str) -> str:
        d, m, y = int(day_str), int(month_str), int(year_str)
        if not (1 <= m <= 12 and 1 <= d <= 31):
            raise ValueError(f"Invalid date: D={d}, M={m}")
        day_text = self._ordinals.get(str(d))
        month_text = self._months.get(str(m))
        if day_text is None or month_text is None:
            raise ValueError(f"Day '{d}' or month '{m}' out of range for lookup.")
        year_text = self._to_cardinal(y)
        return f"{day_text} {month_text} {year_text}"

    def _replace_ymd(self, match: re.Match[str]) -> str:
        try:
            y, m, d = int(match.group(1)), int(match.group(2)), int(match.group(3))
            suffix = (match.group(4) or "").lstrip("-")
            if not (1 <= m <= 12 and 1 <= d <= 31):
                return match.group(0)
            day_text = self._ordinals.get(str(d))
            month_text = self._months.get(str(m))
            if day_text is None or month_text is None:
                return match.group(0)
            year_text = self._to_cardinal(y)
            day_text = self._fuse_day_suffix(day_text, suffix)
            return f"{year_text} {month_text} {day_text}{suffix}"
        except Exception:
            return match.group(0)

    def _replace_y_month_d(self, match: re.Match[str]) -> str:
        try:
            y = int(match.group(1))
            month_str = match.group(2).lower()
            d = int(match.group(3))
            suffix = (match.group(4) or "").lstrip("-")
            if not (1 <= d <= 31):
                return match.group(0)
            day_text = self._ordinals.get(str(d))
            month_num = _MONTH_NAMES_HU.get(month_str)
            month_text = (
                self._months.get(str(month_num)) if month_num else match.group(2)
            )
            if day_text is None:
                return match.group(0)
            year_text = self._to_cardinal(y)
            day_text = self._fuse_day_suffix(day_text, suffix)
            return f"{year_text} {month_text} {day_text}{suffix}"
        except Exception:
            return match.group(0)

    @staticmethod
    def _fuse_day_suffix(day_text: str, suffix: str) -> str:
        """Adjust the ordinal's final vowel before an attached case suffix
        (első + én → elsején, első + je → elseje)."""
        if day_text.endswith("ő") and suffix.startswith("j"):
            return day_text[:-1] + "e"
        if day_text.endswith("ő") and suffix.startswith("é"):
            return day_text[:-1] + "ej"
        return day_text
