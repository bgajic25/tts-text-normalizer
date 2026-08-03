import re
from collections.abc import Mapping

from .base_handler import CroatianBaseHandler

# Round hundreds/thousands carry the ordinal ending themselves — the tail of
# the year is the only ordinal component (see _compose_year_ordinal). The
# genitive counterparts live in base_handler.py, shared with the date handler.
_HUNDREDS_FEMININE: Mapping[int, str] = {
    1: "stota", 2: "dvjestota", 3: "tristota", 4: "četiristota",
    5: "petstota", 6: "šeststota", 7: "sedamstota", 8: "osamstota",
    9: "devetstota",
}
_THOUSANDS_FEMININE: Mapping[int, str] = {
    1: "tisućita", 2: "dvijetisućita", 3: "tritisućita", 4: "četiritisućita",
    5: "pettisućita", 6: "šesttisućita", 7: "sedamtisućita",
    8: "osamtisućita", 9: "devettisućita",
}
_HUNDREDS_NEUTER: Mapping[int, str] = {
    1: "stoto", 2: "dvjestoto", 3: "tristoto", 4: "četiristoto",
    5: "petstoto", 6: "šeststoto", 7: "sedamstoto", 8: "osamstoto",
    9: "devetstoto",
}
_THOUSANDS_NEUTER: Mapping[int, str] = {
    1: "tisućito", 2: "dvijetisućito", 3: "tritisućito", 4: "četiritisućito",
    5: "pettisućito", 6: "šesttisućito", 7: "sedamtisućito",
    8: "osamtisućito", 9: "devettisućito",
}

# A digit run that is part of a space-grouped thousand ("35 000", "806 341",
# "1 000 000") is never a year: Croatian groups thousands that way (see
# ``space_grouped_thousands``), and this handler runs BEFORE the number handler
# that reads the whole group. Without the guard the group was split — "35 000"
# came out as "trideset pet nula", "35 000." as "trideset pet stota" and
# "806 341" as "osamsto šest tristo četrdeset jedan".
# Both ends must be refused, or the surviving one still splits the group: a
# 3-digit TAIL after "<digit><space>", and a 3-digit HEAD before "<space><3
# digits>". A 4-digit head ("1999 2000", "555 1234") is not a grouping shape,
# so real years and phone numbers keep their reading.
# Only the BARE rules need this: a year is never written with a thousands
# separator, so the rules anchored on "godine"/"godini"/"godište"/"godinu"
# keep matching whatever precedes them.
_NOT_GROUPED_THOUSANDS = (
    r"(?!(?<=\d[ \u00A0])\d{3}(?!\d))"
    r"(?!\d{3}[ \u00A0]\d{3}(?!\d))"
)


class CroatianYearHandler(CroatianBaseHandler):
    """
    Normalizes years for Croatian. It handles multiple cases:
    1. "2023. godine" -> "dvije tisuće dvadeset treće godine"
    2. "2021. godište" -> "dvije tisuće dvadeset prvo godište"
    3. "2021." -> "dvije tisuće dvadeset prva."
    4. "2021" -> "dvije tisuće dvadeset jedan"
    """

    def __init__(self) -> None:
        self._ordinals_neuter: dict[str, str] = self._load_json_data(
            "ordinals_neuter.json"
        )
        self._ordinals_feminine: dict[str, str] = self._load_json_data(
            "ordinals_feminine.json"
        )

    def _apply(self, text: str) -> str:
        text = re.sub(
            r"\b(\d{3,4})\.\s*godine\b",
            lambda m: self._replace_genitive(m.group(1)),
            text
        )
        text = re.sub(
            r"\b(\d{3,4})\.\s*godini\b",
            lambda m: self._replace_locative(m.group(1)),
            text
        )
        text = re.sub(
            r"\b(\d{3,4})\.\s*(godište|izdanje|kolo)\b",
            lambda m: self._replace_neuter(m.group(1), m.group(2)),
            text
        )
        text = re.sub(
            r"\b(\d{3,4})\.\s*godinu\b",
            lambda m: self._replace_accusative(m.group(1)),
            text
        )
        # "iz 1999." / "od 2001." — genitive-governing preposition before a
        # bare year, and "lipnja 2000." — month name (genitive) before a
        # bare year. Both must run before the generic feminine rules.
        text = re.sub(
            r"\b(iz|od|do|prije|poslije|nakon|oko|krajem|početkom|sredinom"
            r"|tijekom)"
            r"\s+(\d{3,4})\.(?!\s*(?:godine|godini|godinu|godište|izdanje|kolo))(?!\d)",
            lambda m: f"{m.group(1)} {self._replace_genitive_bare(m.group(2))}",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"\b(siječnja|veljače|ožujka|travnja|svibnja|lipnja|srpnja"
            r"|kolovoza|rujna|listopada|studenoga|studenog|prosinca)"
            r"\s+(\d{3,4})\.(?!\s*(?:godine|godini|godinu|godište|izdanje|kolo))(?!\d)",
            lambda m: f"{m.group(1)} {self._replace_genitive_bare(m.group(2))}",
            text,
            flags=re.IGNORECASE,
        )
        # Mid-sentence: "YYYY." followed by space → no period in output
        text = re.sub(
            r"\b" + _NOT_GROUPED_THOUSANDS +
            r"(\d{3,4})\.(?!\s*(godine|godini|godinu|godište|izdanje|kolo))"
            r"(?!\d)(?=\s)",
            lambda m: self._replace_feminine_bare(m.group(1)),
            text
        )
        # End-of-sentence: "YYYY." not followed by space → period kept
        text = re.sub(
            r"\b" + _NOT_GROUPED_THOUSANDS +
            r"(\d{3,4})\.(?!\s*(godine|godini|godinu|godište|izdanje|kolo))(?!\d)",
            lambda m: self._replace_feminine(m.group(1)),
            text
        )
        text = re.sub(
            r"(?<![\d.])" + _NOT_GROUPED_THOUSANDS +
            r"(\d{3,4})(?!\.)(?!\d)(?![°%])(?![.,]\d)\b",
            lambda m: self._replace_nominative(m.group(1)),
            text
        )
        return text

    def _replace_genitive(self, year_str: str) -> str:
        try:
            year = int(year_str)
            year_text_genitive = self._to_year_genitive(year)
            return f"{year_text_genitive} godine"
        except Exception:
            return f"{year_str}. godine"

    def _replace_neuter(self, year_str: str, noun: str) -> str:
        try:
            year = int(year_str)
            year_text = self._to_year_neuter(year)
            return f"{year_text} {noun}"
        except Exception:
            return f"{year_str}. {noun}"

    def _replace_feminine(self, year_str: str) -> str:
        try:
            year = int(year_str)
            if self._reads_as_cardinal(year):
                return f"{self._to_cardinal(year)}."
            year_text = self._to_year_feminine(year)
            return f"{year_text}."
        except Exception:
            return f"{year_str}."

    def _replace_feminine_bare(self, year_str: str) -> str:
        """Like _replace_feminine but without trailing period (mid-sentence use)."""
        try:
            year = int(year_str)
            if self._reads_as_cardinal(year):
                # Read as a quantity, so the period is sentence punctuation
                # and not the ordinal marker — it has to survive:
                # "Prodali smo 1500. Bilo je dobro." keeps the sentence break.
                return f"{self._to_cardinal(year)}."
            return self._to_year_feminine(year)
        except Exception:
            return year_str

    def _replace_accusative(self, year_str: str) -> str:
        try:
            year = int(year_str)
            year_text = self._to_year_feminine(year)
            # Feminine nominative -> accusative: trailing -a -> -u
            # ("dvadeseta" -> "dvadesetu", "dvijetisućita" -> "dvijetisućitu")
            if year_text.endswith('a'):
                year_text = year_text[:-1] + 'u'
            return f"{year_text} godinu"
        except Exception:
            return f"{year_str}. godinu"

    def _replace_genitive_bare(self, year_str: str) -> str:
        """Genitive year without the "godine" noun ("iz 1999." -> "iz ...devete")."""
        try:
            year = int(year_str)
            return self._to_year_genitive(year)
        except Exception:
            return f"{year_str}."

    def _replace_locative(self, year_str: str) -> str:
        try:
            year = int(year_str)
            year_text = self._to_year_feminine(year)
            # Convert feminine nominative to locative: -a → -oj
            if year_text.endswith('a'):
                year_text = year_text[:-1] + 'oj'
            return f"{year_text} godini"
        except Exception:
            return f"{year_str}. godini"

    def _replace_nominative(self, year_str: str) -> str:
        try:
            year = int(year_str)
            return self._to_year(year)
        except Exception:
            return year_str

    @staticmethod
    def _reads_as_cardinal(y: int) -> bool:
        """Whether a bare "NNNN." with NO year cue (no "godine"/"godini"/
        "godinu"/"godište", no preposition, no month name) is a quantity
        rather than a year, and must be read as a plain cardinal:

        - a round thousand — "Ukupno 4000." is a count, so "četiri tisuće",
          not the year "četiritisućita";
        - anything below 1900, which is virtually never a bare year in
          running text ("Ima 500." -> "petsto", not "petstota").

        Years WITH a cue keep the full ordinal reading in every case form,
        so "4000. godine" is still "četiritisućite godine".
        """
        return y < 1900 or y % 1000 == 0

    def _to_year_feminine(self, y: int) -> str:
        return self._compose_year_ordinal(
            y, _THOUSANDS_FEMININE, _HUNDREDS_FEMININE,
            self._get_ordinal_feminine_suffix,
        )

    def _to_year_neuter(self, y: int) -> str:
        return self._compose_year_ordinal(
            y, _THOUSANDS_NEUTER, _HUNDREDS_NEUTER,
            self._get_ordinal_neuter_suffix,
        )

    def _get_ordinal_feminine_suffix(self, n: int) -> str:
        if 1 <= n <= 31 and str(n) in self._ordinals_feminine:
            return self._ordinals_feminine[str(n)]

        tens = n // 10
        ones = n % 10

        ones_feminine = {
            1: "prva", 2: "druga", 3: "treća", 4: "četvrta",
            5: "peta", 6: "šesta", 7: "sedma", 8: "osma", 9: "deveta"
        }
        tens_names = {
            2: "dvadeset", 3: "trideset", 4: "četrdeset", 5: "pedeset",
            6: "šezdeset", 7: "sedamdeset", 8: "osamdeset", 9: "devedeset"
        }
        tens_feminine = {
            1: "deseta", 2: "dvadeseta", 3: "trideseta", 4: "četrdeseta",
            5: "pedeseta", 6: "šezdeseta", 7: "sedamdeseta",
            8: "osamdeseta", 9: "devedeseta"
        }

        if ones == 0:
            return tens_feminine.get(tens, "")
        else:
            return f"{tens_names.get(tens, '')} {ones_feminine.get(ones, '')}".strip()

    def _get_ordinal_neuter_suffix(self, n: int) -> str:
        if 1 <= n <= 31 and str(n) in self._ordinals_neuter:
            return self._ordinals_neuter[str(n)]

        tens = n // 10
        ones = n % 10

        ones_neuter = {
            1: "prvo", 2: "drugo", 3: "treće", 4: "četvrto",
            5: "peto", 6: "šesto", 7: "sedmo", 8: "osmo", 9: "deveto"
        }
        tens_names = {
            2: "dvadeset", 3: "trideset", 4: "četrdeset", 5: "pedeset",
            6: "šezdeset", 7: "sedamdeset", 8: "osamdeset", 9: "devedeset"
        }
        tens_neuter = {
            1: "deseto", 2: "dvadeseto", 3: "trideseto", 4: "četrdeseto",
            5: "pedeseto", 6: "šezdeseto", 7: "sedamdeseto",
            8: "osamdeseto", 9: "devedeseto"
        }

        if ones == 0:
            return tens_neuter.get(tens, "")
        else:
            return f"{tens_names.get(tens, '')} {ones_neuter.get(ones, '')}".strip()
