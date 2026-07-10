import re

from num2words import num2words

from .base_handler import SlovenianBaseHandler


class SlovenianYearHandler(SlovenianBaseHandler):

    def handle(self, text: str) -> str:
        # "2023. leta" -> ordinal genitive
        text = re.sub(
            r"\b(\d{3,4})\.\s*leta\b",
            lambda m: self._replace_genitive(m.group(1)),
            text
        )
        # "leta/leto/letu/letom 2023" -> cardinal (Slovenian reads a year
        # after any form of "leto" as a cardinal number)
        text = re.sub(
            r"\b(let(?:a|o|u|om))\s+(\d{3,4})\b",
            lambda m: f"{m.group(1)} " + self._replace_cardinal(m.group(2)),
            text
        )
        # Month name (genitive) before "YYYY." -> cardinal, mirroring the
        # sr year handler's month rule ("16. junija 1903." must not become
        # the masculine ordinal "tisočdevetstotretji"). Mid-sentence drops
        # the period, sentence-final keeps it.
        months = (
            r"januarja|februarja|marca|aprila|maja|junija"
            r"|julija|avgusta|septembra|oktobra|novembra|decembra"
        )
        text = re.sub(
            rf"\b({months})\s+(\d{{3,4}})\.(?!\d)(?=\s)",
            lambda m: f"{m.group(1)} {self._replace_cardinal(m.group(2))}",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            rf"\b({months})\s+(\d{{3,4}})\.(?!\d)",
            lambda m: f"{m.group(1)} {self._replace_cardinal(m.group(2))}.",
            text,
            flags=re.IGNORECASE,
        )
        # "YYYY." mid-sentence -> ordinal without period
        text = re.sub(
            r"\b(\d{3,4})\.(?!\s*let)(?!\d)(?=\s)",
            lambda m: self._replace_ordinal_bare(m.group(1)),
            text
        )
        # "YYYY." end -> ordinal with period
        text = re.sub(
            r"\b(\d{3,4})\.(?!\s*let)(?!\d)",
            lambda m: self._replace_ordinal_bare(m.group(1)) + ".",
            text
        )
        # Bare "YYYY" -> cardinal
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
            y = int(year_str)
            ordinal = num2words(y, lang="sl", to="ordinal")
            return f"{self._to_genitive(ordinal)} leta"
        except Exception:
            return f"{year_str}. leta"

    def _replace_ordinal_bare(self, year_str: str) -> str:
        try:
            y = int(year_str)
            return str(num2words(y, lang="sl", to="ordinal"))
        except Exception:
            return year_str

    def _replace_cardinal(self, year_str: str) -> str:
        try:
            return str(num2words(int(year_str), lang="sl"))
        except Exception:
            return year_str

    @staticmethod
    def _to_genitive(text: str) -> str:
        """Convert Slovenian ordinal to genitive: -i -> -ega."""
        words = text.split()
        last = words[-1]
        if last.endswith("ti"):
            last = last[:-2] + "tega"
        elif last.endswith("vi"):
            last = last[:-2] + "vega"
        elif last.endswith("ni"):
            last = last[:-2] + "nega"
        elif last.endswith("i"):
            last = last[:-1] + "ega"
        words[-1] = last
        return " ".join(words)
