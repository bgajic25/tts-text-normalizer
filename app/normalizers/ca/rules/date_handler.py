import re

from .base_handler import CatalanBaseHandler, safe_replacement


class CatalanDateHandler(CatalanBaseHandler):
    """
    Normalizes numeric dates (D.M.YYYY / D/M/YYYY, day-first) into
    "{dia} de {mes} de {any}". Day 1 uses the ordinal "primer".
    """

    pattern = re.compile(r"\b(\d{1,2})[\/\.](\d{1,2})[\/\.](\d{4})\.?\b")

    def __init__(self) -> None:
        self._months = self._load_json_data("months.json")

    @safe_replacement
    def _replace(self, day_str: str, month_str: str, year_str: str) -> str:
        d, m, y = int(day_str), int(month_str), int(year_str)
        if not (1 <= m <= 12 and 1 <= d <= 31):
            raise ValueError(f"Invalid date: D={d}, M={m}")
        month_text = self._months.get(str(m))
        if month_text is None:
            raise ValueError(f"Month '{m}' out of range.")
        day_text = "primer" if d == 1 else self._to_cardinal(d)
        year_text = self._to_cardinal(y)
        return f"{day_text} de {month_text} de {year_text}"
