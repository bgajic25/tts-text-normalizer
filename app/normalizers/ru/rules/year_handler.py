import re

from num2words import num2words

from .base_handler import RussianBaseHandler


class YearHandler(RussianBaseHandler):
    """
    Normalizes years in Russian. Handles multiple cases:
    1. "2023 года" -> "две тысячи двадцать третьего года"
    2. "2023 год" -> "две тысячи двадцать третий год"
    3. "2023." -> "две тысячи двадцать третьего."
    4. "2023" -> "две тысячи двадцать три"
    """

    def handle(self, text: str) -> str:
        text = re.sub(
            r"\b(\d{3,4})\s+года\b",
            lambda m: self._replace_genitive(m.group(1)),
            text
        )
        text = re.sub(
            r"\b(\d{3,4})\s+год\b",
            lambda m: self._replace_nominative_year(m.group(1)),
            text
        )
        text = re.sub(
            r"\b(\d{3,4})\s+году\b",
            lambda m: self._replace_prepositional(m.group(1)),
            text
        )
        # "2001. году" → "две тысячи первом году" (no period)
        text = re.sub(
            r"\b(\d{3,4})\.\s*году\b",
            lambda m: self._replace_prepositional(m.group(1)),
            text
        )
        # "в 2001." mid-sentence (followed by space) → no period
        text = re.sub(
            r"\bв\s+(\d{3,4})\.(?!\d)(?=\s)",
            lambda m: "в " + self._replace_prepositional_bare(m.group(1)),
            text
        )
        # "в 2001." end-of-sentence → keep period
        text = re.sub(
            r"\bв\s+(\d{3,4})\.(?!\d)",
            lambda m: "в " + self._replace_prepositional_bare(m.group(1)) + ".",
            text
        )
        # "YYYY." mid-sentence → genitive without period
        text = re.sub(
            r"\b(\d{3,4})\.(?!\s*год)(?!\d)(?=\s)",
            lambda m: self._replace_without_period(m.group(1)),
            text
        )
        # "YYYY." end-of-sentence → genitive with period
        text = re.sub(
            r"\b(\d{3,4})\.(?!\s*год)(?!\d)",
            lambda m: self._replace_with_period(m.group(1)),
            text
        )
        text = re.sub(
            r"(?<![\d.])(\d{3,4})(?!\.)(?!\d)(?![°%])\b",
            lambda m: self._replace_cardinal(m.group(1)),
            text
        )
        if self._next_handler:
            return self._next_handler.handle(text)
        return text

    def _replace_genitive(self, year_str: str) -> str:
        try:
            year = int(year_str)
            return f"{self._to_year_genitive(year)} года"
        except Exception:
            return f"{year_str} года"

    def _replace_nominative_year(self, year_str: str) -> str:
        try:
            year = int(year_str)
            ordinal = num2words(year, lang="ru", to="ordinal")
            return f"{ordinal} год"
        except Exception:
            return f"{year_str} год"

    def _replace_with_period(self, year_str: str) -> str:
        try:
            year = int(year_str)
            return f"{self._to_year_genitive(year)}."
        except Exception:
            return f"{year_str}."

    def _replace_without_period(self, year_str: str) -> str:
        """Like _replace_with_period but no trailing period (mid-sentence use)."""
        try:
            year = int(year_str)
            return self._to_year_genitive(year)
        except Exception:
            return year_str

    def _replace_prepositional(self, year_str: str) -> str:
        try:
            year = int(year_str)
            ordinal = num2words(year, lang="ru", to="ordinal")
            prep = self._ordinal_to_prepositional(ordinal)
            return f"{prep} году"
        except Exception:
            return f"{year_str} году"

    def _replace_prepositional_bare(self, year_str: str) -> str:
        try:
            year = int(year_str)
            ordinal = num2words(year, lang="ru", to="ordinal")
            return self._ordinal_to_prepositional(ordinal)
        except Exception:
            return year_str

    def _replace_cardinal(self, year_str: str) -> str:
        try:
            year = int(year_str)
            return str(num2words(year, lang="ru"))
        except Exception:
            return year_str

    def _to_year_genitive(self, y: int) -> str:
        ordinal = num2words(y, lang="ru", to="ordinal")
        return self._ordinal_to_genitive(ordinal)

    @staticmethod
    def _ordinal_to_prepositional(text: str) -> str:
        words = text.split()
        last = words[-1]
        if last == "третий":
            last = "третьем"
        elif last.endswith("ый") or last.endswith("ой"):
            last = last[:-2] + "ом"
        elif last.endswith("ий"):
            last = last[:-2] + "ем"
        words[-1] = last
        return " ".join(words)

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
