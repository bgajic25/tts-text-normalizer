import re

from num2words import num2words

from .base_handler import CroatianBaseHandler


class YearHandler(CroatianBaseHandler):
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

    def handle(self, text: str) -> str:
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
            r"\b(\d{3,4})\.(?!\s*(godine|godini|godinu|godište|izdanje|kolo))(?!\d)(?=\s)",
            lambda m: self._replace_feminine_bare(m.group(1)),
            text
        )
        # End-of-sentence: "YYYY." not followed by space → period kept
        text = re.sub(
            r"\b(\d{3,4})\.(?!\s*(godine|godini|godinu|godište|izdanje|kolo))(?!\d)",
            lambda m: self._replace_feminine(m.group(1)),
            text
        )
        text = re.sub(
            r"(?<![\d.])(\d{3,4})(?!\.)(?!\d)(?![°%])\b",
            lambda m: self._replace_nominative(m.group(1)),
            text
        )
        if self._next_handler:
            return self._next_handler.handle(text)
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
            year_text = self._to_year_feminine(year)
            return f"{year_text}."
        except Exception:
            return f"{year_str}."

    def _replace_feminine_bare(self, year_str: str) -> str:
        """Like _replace_feminine but without trailing period (mid-sentence use)."""
        try:
            year = int(year_str)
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

    def _to_year_feminine(self, y: int) -> str:
        if y >= 2000:
            result = "dvije tisuće"
            remainder = y % 1000
            if remainder > 0:
                result += f" {self._get_ordinal_feminine_suffix(remainder)}"
            else:
                result = "dvijetisućita"
        elif y >= 1900:
            result = "tisuću devetsto"
            remainder = y % 100
            if remainder == 0:
                result += "ta"
            else:
                result += f" {self._get_ordinal_feminine_suffix(remainder)}"
        else:
            hundreds = (y % 1000) // 100
            remainder = y % 100
            thousands = y // 1000
            thousands_text = self._to_cardinal(thousands * 1000)
            hundreds_map = {
                1: "sto", 2: "dvjesto", 3: "tristo", 4: "četiristo",
                5: "petsto", 6: "šesto", 7: "sedamsto", 8: "osamsto", 9: "devetsto"
            }
            hundreds_text = hundreds_map.get(hundreds, "")
            if remainder == 0:
                suffix = ""
            else:
                suffix = " " + self._get_ordinal_feminine_suffix(remainder)
            parts = [thousands_text]
            if hundreds_text:
                parts.append(hundreds_text)
            return " ".join(parts) + suffix

        return result

    def _to_year_neuter(self, y: int) -> str:
        if y >= 2000:
            result = "dvije tisuće"
            remainder = y % 1000
            if remainder > 0:
                result += f" {self._get_ordinal_neuter_suffix(remainder)}"
            else:
                result = "dvijetisućito"
        elif y >= 1900:
            result = "tisuću devetsto"
            remainder = y % 100
            if remainder == 0:
                result += "to"
            else:
                result += f" {self._get_ordinal_neuter_suffix(remainder)}"
        else:
            hundreds = (y % 1000) // 100
            remainder = y % 100
            thousands = y // 1000
            thousands_text = self._to_cardinal(thousands * 1000)
            hundreds_map = {
                1: "sto", 2: "dvjesto", 3: "tristo", 4: "četiristo",
                5: "petsto", 6: "šesto", 7: "sedamsto", 8: "osamsto", 9: "devetsto"
            }
            hundreds_text = hundreds_map.get(hundreds, "")
            if remainder == 0:
                suffix = ""
            else:
                suffix = " " + self._get_ordinal_neuter_suffix(remainder)
            parts = [thousands_text]
            if hundreds_text:
                parts.append(hundreds_text)
            return " ".join(parts) + suffix

        return result

    def _to_year_genitive(self, y: int) -> str:
        if y >= 2000:
            if y == 2000:
                return "dvijetisućite"

            result = "dvije tisuće"
            remainder = y % 1000
            if remainder > 0:
                result += f" {self._get_ordinal_genitive_suffix(remainder)}"
            return result
        elif y >= 1900:
            result = "tisuću devetsto"
            remainder = y % 100
            if remainder == 0:
                return result + "te"
            else:
                result += f" {self._get_ordinal_genitive_suffix(remainder)}"
            return result

        hundreds = (y % 1000) // 100
        remainder = y % 100
        thousands = y // 1000
        thousands_text = self._to_cardinal(thousands * 1000)
        hundreds_map = {
            1: "sto", 2: "dvjesto", 3: "tristo", 4: "četiristo",
            5: "petsto", 6: "šesto", 7: "sedamsto", 8: "osamsto", 9: "devetsto"
        }
        hundreds_text = hundreds_map.get(hundreds, "")
        if remainder == 0:
            suffix = ""
        else:
            suffix = " " + self._get_ordinal_genitive_suffix(remainder)
        parts = [thousands_text]
        if hundreds_text:
            parts.append(hundreds_text)
        return " ".join(parts) + suffix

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
            return ones_genitive.get(n, "")
        if n == 10:
            return tens_genitive.get(1, "")
        if 11 <= n <= 19:
            return teens_genitive.get(n, "")
        if 20 <= n <= 99:
            if ones == 0:
                return tens_genitive.get(tens, "")
            else:
                combined = f"{tens_names.get(tens, '')} {ones_genitive.get(ones, '')}"
                return combined.strip()

        return str(num2words(n, lang='hr', to='ordinal'))
