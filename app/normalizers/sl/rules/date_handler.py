import re

from num2words import num2words

from .base_handler import SlovenianBaseHandler, safe_replacement


class SlovenianDateHandler(SlovenianBaseHandler):
    pattern = re.compile(r"\b(\d{1,2})[\/\.](\d{1,2})[\/\.](\d{4})\.?\b")

    def __init__(self) -> None:
        self._months = self._load_json_data("months.json")
        self._ordinals = self._load_json_data("ordinals.json")

    @safe_replacement
    def _replace(self, day_str: str, month_str: str, year_str: str) -> str:
        d, m, y = int(day_str), int(month_str), int(year_str)
        if not (1 <= m <= 12 and 1 <= d <= 31):
            raise ValueError(f"Invalid date: D={d}, M={m}")
        month_text = self._months.get(str(m))
        if month_text is None:
            raise ValueError(f"Month '{m}' out of range.")
        day_text = self._ordinals.get(str(d))
        if day_text is None:
            raise ValueError(f"Day '{d}' out of range.")
        year_text = num2words(y, lang="sl")
        return f"{day_text} {month_text} {year_text}"
