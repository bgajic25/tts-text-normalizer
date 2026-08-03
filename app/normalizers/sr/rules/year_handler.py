import re
from collections.abc import Callable

from num2words import num2words

from .base_handler import SerbianBaseHandler

# A round thousand is ONE compound ordinal word in Serbian, not "N hiljada" +
# an ordinal: 1000. "hiljaditi", 2000. "dvehiljaditi", 3000. "trohiljaditi".
# Only the stem is stored; the case ending is appended by ``_to_year_case``.
_THOUSANDS_ORDINAL_STEM = {
    1: "hiljadit", 2: "dvehiljadit", 3: "trohiljadit", 4: "četvorohiljadit",
    5: "pethiljadit", 6: "šesthiljadit", 7: "sedamhiljadit",
    8: "osamhiljadit", 9: "devethiljadit",
}

# Cardinal hundreds, used when a smaller part follows and carries the
# ordinal ending itself ("1905." -> "hiljadu DEVETSTO pete").
_HUNDREDS_CARDINAL = {
    1: "sto", 2: "dvesta", 3: "trista", 4: "četiristo",
    5: "petsto", 6: "šesto", 7: "sedamsto", 8: "osamsto", 9: "devetsto",
}

# Round hundreds carry the ordinal themselves ("800." -> "osamstota",
# "2100." -> "dve hiljade stota"). Note these are NOT the cardinals above
# plus a suffix: 200. is "dvestota", not "dvestata"; 600. is "šeststota",
# not "šestota".
_HUNDREDS_ORDINAL_STEM = {
    1: "stot", 2: "dvestot", 3: "tristot", 4: "četiristot",
    5: "petstot", 6: "šeststot", 7: "sedamstot", 8: "osamstot",
    9: "devetstot",
}


class SerbianYearHandler(SerbianBaseHandler):
    """
    Normalizes years. It handles multiple cases:
    1. "2023. godine" -> "dve hiljade dvadeset treće godine"
    2. "2021. godište" -> "dve hiljade dvadeset prvo godište"
    3. "2021." -> "dve hiljade dvadeset prva."
    4. "2021" -> "dve hiljade dvadeset jedan"
    """

    #: Serbian groups thousands with a space ("35 000"), and this handler
    #: runs BEFORE the number handler — so without these guards it reads the
    #: "000" group of a grouped number as a bare year and the group is lost
    #: ("35 000" -> "trideset pet nula"). A digit + space before the run, or
    #: a space + 3-digit group after it, means the run is part of ONE number
    #: and belongs to the number handler. Only the rules WITHOUT a year noun
    #: ("godine", "godište", ...) need them: a grouped number is never
    #: followed by a year noun.
    _NOT_GROUPED_LEFT = r"(?<!\d[ \u00A0])"
    _NOT_GROUPED_RIGHT = r"(?![ \u00A0]\d{3}(?!\d))"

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
        # bare year, and "januara 2000." — month name (genitive) before a
        # bare year. Both must run before the generic feminine rules.
        text = re.sub(
            r"\b(iz|od|do|pre|posle|nakon|oko|krajem|početkom|sredinom|tokom)"
            r"\s+(\d{3,4})\.(?!\s*(?:godine|godini|godinu|godište|izdanje|kolo))(?!\d)",
            lambda m: f"{m.group(1)} {self._replace_genitive_bare(m.group(2))}",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            r"\b(januara|februara|marta|aprila|maja|juna|jula|avgusta"
            r"|septembra|oktobra|novembra|decembra)"
            r"\s+(\d{3,4})\.(?!\s*(?:godine|godini|godinu|godište|izdanje|kolo))(?!\d)",
            lambda m: f"{m.group(1)} {self._replace_genitive_bare(m.group(2))}",
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(
            self._NOT_GROUPED_LEFT
            + r"\b(\d{3,4})\.(?!\s*(godine|godini|godinu|godište|izdanje|kolo))"
            r"(?!\d)(?=\s)",
            lambda m: self._replace_feminine_bare(m.group(1)),
            text
        )
        text = re.sub(
            self._NOT_GROUPED_LEFT
            + r"\b(\d{3,4})\.(?!\s*(godine|godini|godinu|godište|izdanje|kolo))(?!\d)",
            lambda m: self._replace_feminine(m.group(1)),
            text
        )
        text = re.sub(
            r"(?<![\d.])" + self._NOT_GROUPED_LEFT
            + r"(\d{3,4})(?!\.)(?!\d)(?![°%])(?![.,]\d)\b" + self._NOT_GROUPED_RIGHT,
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
                # "Kupili smo 5000. Bilo je skupo." keeps the sentence break.
                return f"{self._to_cardinal(year)}."
            return self._to_year_feminine(year)
        except Exception:
            return year_str

    def _replace_accusative(self, year_str: str) -> str:
        try:
            year = int(year_str)
            year_text = self._to_year_feminine(year)
            # Feminine nominative -> accusative: trailing -a -> -u
            # ("dvadeseta" -> "dvadesetu", "dvehiljadita" -> "dvehiljaditu")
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
            year_text = str(num2words(year, lang="sr", to="year"))
            if year_text.startswith("jedna hiljada"):
                year_text = year_text.replace("jedna hiljada", "hiljadu", 1)
            return year_text
        except Exception:
            return year_str

    def to_year_genitive(self, y: int) -> str:
        """Public entry point for the genitive year ("2023" -> "dve hiljade
        treće"). Used by SerbianDateHandler so a year inside a full date and a
        bare year can never disagree."""
        return self._to_year_genitive(y)

    def _to_year_case(
        self, y: int, ending: str, ordinal: Callable[[int], str]
    ) -> str:
        """A year as an ordinal in one case form.

        Serbian inflects only the LAST component of the numeral and leaves
        everything before it cardinal: "hiljadu devetsto devedeset devetA".
        ``ending`` is the case ending appended to the compound stems — "a"
        (feminine nominative), "o" (neuter), "e" (feminine genitive) — and
        ``ordinal`` renders the final 1-99 part in that same case.

        The thousands are read from the number itself, so every year up to
        9999 works: the old code hard-coded "dve hiljade" for everything
        ``>= 2000``, which said "dvehiljadita" for 3000/5000/9000 and lost
        the hundreds of 2100-2999.
        """
        if y <= 0:
            return self._to_cardinal(y)

        thousands, hundreds, rest = y // 1000, (y % 1000) // 100, y % 100

        if rest == 0 and hundreds == 0:
            # Round thousand -> one compound word: 5000. -> "pethiljadita".
            return _THOUSANDS_ORDINAL_STEM[thousands] + ending

        parts = []
        if thousands:
            # 3-digit years have no thousands part; joining num2words(0)
            # here used to produce "nula devetsto pete".
            parts.append(self._to_cardinal(thousands * 1000))
        if rest == 0:
            # Round hundreds carry the ordinal: "pre 800." -> "pre osamstote".
            parts.append(_HUNDREDS_ORDINAL_STEM[hundreds] + ending)
        else:
            if hundreds:
                parts.append(_HUNDREDS_CARDINAL[hundreds])
            parts.append(ordinal(rest))
        return " ".join(parts)

    def _to_year_feminine(self, y: int) -> str:
        return self._to_year_case(y, "a", self._get_ordinal_feminine_suffix)

    def _to_year_neuter(self, y: int) -> str:
        return self._to_year_case(y, "o", self._get_ordinal_neuter_suffix)

    def _to_year_genitive(self, y: int) -> str:
        return self._to_year_case(y, "e", self._get_ordinal_genitive_suffix)

    @staticmethod
    def _reads_as_cardinal(y: int) -> bool:
        """Whether a bare "NNNN." with NO year cue (no "godine"/"godini"/
        "godinu"/"godište", no preposition, no month name) is a quantity
        rather than a year, and must be read as a plain cardinal:

        - a round thousand — "Cena je 5000." is a price, so "pet hiljada",
          not the year "pethiljadita";
        - anything below 1900, which is virtually never a bare year in
          running text ("Ima 500." -> "petsto", not "petstota").

        Years WITH a cue keep the full ordinal reading in every case form,
        so "5000. godine" is still "pethiljadite godine".
        """
        return y < 1900 or y % 1000 == 0

    def _get_ordinal_feminine_suffix(self, n: int) -> str:
        if n <= 31 and str(n) in self._ordinals_feminine:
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
            return tens_feminine[tens]
        else:
            return f"{tens_names[tens]} {ones_feminine[ones]}"

    def _get_ordinal_neuter_suffix(self, n: int) -> str:
        if n <= 31 and str(n) in self._ordinals_neuter:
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
            return tens_neuter[tens]
        else:
            return f"{tens_names[tens]} {ones_neuter[ones]}"

    def _get_ordinal_genitive_suffix(self, n: int) -> str:
        tens = n // 10
        ones = n % 10

        ones_genitive = {
            1: "prve", 2: "druge", 3: "treće", 4: "četvrte",
            5: "pete", 6: "šeste", 7: "sedme", 8: "osme", 9: "devete"
        }
        teens_genitive = {
            11: "jedanaeste", 12: "dvanaeste", 13: "trinaeste",
            14: "četrnaeste", 15: "petnaeste", 16: "šesnaeste",
            17: "sedamnaeste", 18: "osamnaeste", 19: "devetnaeste"
        }
        tens_names = {
            2: "dvadeset", 3: "trideset", 4: "četrdeset", 5: "pedeset",
            6: "šezdeset", 7: "sedamdeset", 8: "osamdeset", 9: "devedeset"
        }
        tens_genitive = {
            1: "desete", 2: "dvadesete", 3: "tridesete", 4: "četrdesete",
            5: "pedesete", 6: "šezdesete", 7: "sedamdesete",
            8: "osamdesete", 9: "devedesete"
        }

        if 1 <= n <= 9:
            return ones_genitive[n]
        if n == 10:
            return tens_genitive[1]
        if 11 <= n <= 19:
            return teens_genitive[n]
        if 20 <= n <= 99:
            if ones == 0:
                return tens_genitive[tens]
            else:
                return f"{tens_names[tens]} {ones_genitive[ones]}"

        return str(num2words(n, lang='sr', to='ordinal'))
