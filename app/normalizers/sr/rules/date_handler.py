import re

from num2words import num2words

from app.normalizers.base import NormalizationHandler

from .base_handler import SerbianBaseHandler, safe_replacement

_MONTH_NAMES = {
    "januara": 1, "februara": 2, "marta": 3, "aprila": 4,
    "maja": 5, "juna": 6, "jula": 7, "avgusta": 8,
    "septembra": 9, "oktobra": 10, "novembra": 11, "decembra": 12,
    "januar": 1, "februar": 2, "mart": 3, "april": 4,
    "maj": 5, "jun": 6, "jul": 7, "avgust": 8,
    "septembar": 9, "oktobar": 10, "novembar": 11, "decembar": 12,
}


class DateHandler(SerbianBaseHandler):
    """Normalizes dates in DD.MM.YYYY. format and DD. Month format."""
    pattern = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})(\.?)(?=\s|$|[^\d])")
    pattern_mid_sent = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\.(?=\s)")
    pattern_text_month = re.compile(
        r"\b(\d{1,2})\.\s*(" + "|".join(_MONTH_NAMES.keys()) + r")\b",
        re.IGNORECASE
    )

    def __init__(self) -> None:
        self._months_gen = self._load_json_data("months.json")
        self._ordinals_gen = self._load_json_data("ordinals.json")

    def handle(self, text: str) -> str:
        text = self.pattern_mid_sent.sub(self._replace_no_dot, text)
        text = self.pattern.sub(self._replace, text)
        text = self.pattern_text_month.sub(self._replace_text_month, text)
        # Substitutions were applied manually above; skip LanguageBaseHandler's
        # pattern application and just pass the text down the chain.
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

        year_text = self._to_year(y)
        parts = year_text.split()
        last_word = parts[-1]

        cardinal_to_ordinal_genitive = {
            "jedan": "prve", "dva": "druge", "tri": "treće", "četiri": "četvrte",
            "pet": "pete", "šest": "šeste", "sedam": "sedme", "osam": "osme",
            "devet": "devete", "deset": "desete", "jedanaest": "jedanaeste",
            "dvanaest": "dvanaeste", "trinaest": "trinaeste", "četrnaest": "četrnaeste",
            "petnaest": "petnaeste", "šesnaest": "šesnaeste",
            "sedamnaest": "sedamnaeste", "osamnaest": "osamnaeste",
            "devetnaest": "devetnaeste", "dvadeset": "dvadesete",
            "trideset": "tridesete", "četrdeset": "četrdesete", "pedeset": "pedesete",
            "šezdeset": "šezdesete", "sedamdeset": "sedamdesete",
            "osamdeset": "osamdesete",
            "devedeset": "devedesete"
        }

        if last_word in cardinal_to_ordinal_genitive:
            parts[-1] = cardinal_to_ordinal_genitive[last_word]
            year_text = " ".join(parts)
        return f"{day_text} {month_text} {year_text}."

    @safe_replacement
    def _replace_no_dot(self, day_str: str, month_str: str, year_str: str) -> str:
        """Same as _replace but without the trailing period (mid-sentence)."""
        d, m, y = int(day_str), int(month_str), int(year_str)
        if not (1 <= m <= 12 and 1 <= d <= 31):
            raise ValueError(f"Invalid date: D={d}, M={m}")
        day_text = self._ordinals_gen.get(str(d))
        month_text = self._months_gen.get(str(m))
        if day_text is None or month_text is None:
            raise ValueError(f"Day '{d}' or month '{m}' out of range for lookup.")
        year_text = self._to_year(y)
        parts = year_text.split()
        last_word = parts[-1]
        cardinal_to_ordinal_genitive = {
            "jedan": "prve", "dva": "druge", "tri": "treće", "četiri": "četvrte",
            "pet": "pete", "šest": "šeste", "sedam": "sedme", "osam": "osme",
            "devet": "devete", "deset": "desete", "jedanaest": "jedanaeste",
            "dvanaest": "dvanaeste", "trinaest": "trinaeste", "četrnaest": "četrnaeste",
            "petnaest": "petnaeste", "šesnaest": "šesnaeste",
            "sedamnaest": "sedamnaeste", "osamnaest": "osamnaeste",
            "devetnaest": "devetnaeste", "dvadeset": "dvadesete",
            "trideset": "tridesete", "četrdeset": "četrdesete", "pedeset": "pedesete",
            "šezdeset": "šezdesete", "sedamdeset": "sedamdesete",
            "osamdeset": "osamdesete",
            "devedeset": "devedesete"
        }
        if last_word in cardinal_to_ordinal_genitive:
            parts[-1] = cardinal_to_ordinal_genitive[last_word]
            year_text = " ".join(parts)
        return f"{day_text} {month_text} {year_text}"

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
            month_num = _MONTH_NAMES.get(month_str)
            month_text = (
                self._months_gen.get(str(month_num)) if month_num else month_str
            )
            return f"{day_text} {month_text}"
        except Exception:
            return match.group(0)

    def _to_year(self, y: int) -> str:
        text = str(num2words(y, lang="sr", to="year"))
        if text.startswith("jedna hiljada"):
            return text.replace("jedna hiljada", "hiljadu", 1)
        return text
