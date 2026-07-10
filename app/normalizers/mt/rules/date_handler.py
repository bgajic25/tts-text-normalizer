import re

from .base_handler import MalteseBaseHandler, safe_replacement


class MalteseDateHandler(MalteseBaseHandler):
    """
    Normalizes dates in DD/MM/YYYY or DD.MM.YYYY format.

    Maltese convention: "{day} ta' {month} {year}"
    Day 1 uses "l-ewwel"; all other days use cardinals.

    NOTE: the trailing TTSCleanupHandler later strips the word-final
    apostrophe of "ta'" and splits the hyphen of "l-ewwel" — that is part
    of the language-independent TTS cleanup contract, not of this handler.

    Examples (handler output, before TTS cleanup):
    - 25/06/1996 -> ħamsa u għoxrin ta' Ġunju elf u disa' mija u sitta u disgħin
    - 01/01/2023 -> l-ewwel ta' Jannar elfejn u tlieta u għoxrin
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

        day_text = "l-ewwel" if d == 1 else self._to_cardinal(d)
        year_text = self._to_cardinal(y)

        return f"{day_text} ta' {month_text} {year_text}"
