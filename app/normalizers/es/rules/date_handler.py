import re

from .base_handler import SpanishBaseHandler, safe_replacement


class SpanishDateHandler(SpanishBaseHandler):
    """
    Normalizes dates in DD/MM/YYYY or DD.MM.YYYY format (day-first).

    Spanish convention: "[day] de [month] de [year]"
    Day 1 uses the ordinal "primero"; all other days use cardinals.

    Examples:
    - 25/06/1996 -> veinticinco de junio de mil novecientos noventa y seis
    - 01/01/2023 -> primero de enero de dos mil veintitrés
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
        day_text = "primero" if d == 1 else self._to_cardinal(d)
        year_text = self._to_cardinal(y)
        return f"{day_text} de {month_text} de {year_text}"
