import re

from num2words import num2words

from .base_handler import RussianBaseHandler, safe_replacement

_MONTH_NAMES_RU = {
    "января": 1, "февраля": 2, "марта": 3, "апреля": 4,
    "мая": 5, "июня": 6, "июля": 7, "августа": 8,
    "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12,
    "январь": 1, "февраль": 2, "март": 3, "апрель": 4,
    "май": 5, "июнь": 6, "июль": 7, "август": 8,
    "сентябрь": 9, "октябрь": 10, "ноябрь": 11, "декабрь": 12,
}


class DateHandler(RussianBaseHandler):
    """Normalizes dates in DD.MM.YYYY and DD. Month formats."""
    pattern = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})(\.?)(?=\s|$|[^\d])")
    pattern_text_month = re.compile(
        r"\b(\d{1,2})(?:\.|\s+)\s*(" + "|".join(_MONTH_NAMES_RU.keys()) + r")\b",
        re.IGNORECASE
    )

    def __init__(self) -> None:
        self._months_gen = self._load_json_data("months.json")
        self._ordinals_gen = self._load_json_data("ordinals.json")

    def handle(self, text: str) -> str:
        text = self.pattern.sub(self._replace, text)
        text = self.pattern_text_month.sub(self._replace_text_month, text)
        from app.normalizers.base import NormalizationHandler
        return NormalizationHandler.handle(self, text)

    @safe_replacement
    def _replace(
        self, day_str: str, month_str: str, year_str: str, _dot: str = ""
    ) -> str:
        d, m, y = int(day_str), int(month_str), int(year_str)

        if not (1 <= m <= 12 and 1 <= d <= 31):
            raise ValueError(f"Invalid date: D={d}, M={m}")

        day_text = self._ordinals_gen.get(str(d))
        month_text = self._months_gen.get(str(m))

        if day_text is None or month_text is None:
            raise ValueError(f"Day '{d}' or month '{m}' out of range for lookup.")

        year_text = self._to_year_genitive(y)
        return f"{day_text} {month_text} {year_text} года{_dot}"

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
            month_num = _MONTH_NAMES_RU.get(month_str)
            month_text = (
                self._months_gen.get(str(month_num))
                if month_num else match.group(2)
            )
            return f"{day_text} {month_text}"
        except Exception:
            return match.group(0)

    def _to_year_genitive(self, y: int) -> str:
        ordinal = num2words(y, lang="ru", to="ordinal")
        return self._ordinal_to_genitive(ordinal)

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
