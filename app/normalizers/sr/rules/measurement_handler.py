import re
from typing import Any

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import SerbianBaseHandler

# Nominative singular (1) / paucal (2-4) / genitive plural (5+) for the units
# whose measurements.json value is only the 5+ form.
_SR_UNIT_FORMS: dict[str, list[str]] = {
    "l":    ["litar",       "litra",       "litara"],
    "m":    ["metar",       "metra",       "metara"],
    "kg":   ["kilogram",    "kilograma",   "kilograma"],
    "mg":   ["miligram",    "miligrama",   "miligrama"],
    "km":   ["kilometar",   "kilometra",   "kilometara"],
    "cm":   ["centimetar",  "centimetra",  "centimetara"],
    "mm":   ["milimetar",   "milimetra",   "milimetara"],
    "ml":   ["mililitar",   "mililitra",   "mililitara"],
    "min":  ["minut",       "minuta",      "minuta"],
    "s":    ["sekunda",     "sekunde",     "sekundi"],
    "sec":  ["sekunda",     "sekunde",     "sekundi"],
    "ms":   ["milisekunda", "milisekunde", "milisekundi"],
    "Nm":   ["njuton-metar", "njuton-metra", "njuton-metara"],
    "W":    ["vat",         "vata",        "vati"],
    "kW":   ["kilovat",     "kilovata",    "kilovata"],
    "mW":   ["milivat",     "milivata",    "milivati"],
    "kV":   ["kilovolt",    "kilovolta",   "kilovolti"],
    "mV":   ["milivolt",    "milivolta",   "milivolti"],
    "Hz":   ["herc",        "herca",       "herca"],
    "kHz":  ["kiloherc",    "kiloherca",   "kiloherca"],
    "MHz":  ["megaherc",    "megaherca",   "megaherca"],
    "GHz":  ["gigaherc",    "gigaherca",   "gigaherca"],
    "KB":   ["kilobajt",    "kilobajta",   "kilobajta"],
    "MB":   ["megabajt",    "megabajta",   "megabajta"],
    "GB":   ["gigabajt",    "gigabajta",   "gigabajta"],
    "TB":   ["terabajt",    "terabajta",   "terabajta"],
    "px":   ["piksel",      "piksela",     "piksela"],
    "ft":   ["stopa",       "stope",       "stopa"],
    "lb":   ["funta",       "funte",       "funti"],
    "°":    ["stepen",      "stepena",     "stepeni"],
    "°C":   ["stepen Celzijusa", "stepena Celzijusa", "stepeni Celzijusa"],
    "°F":   ["stepen Farenhajta", "stepena Farenhajta", "stepeni Farenhajta"],
    "km/h": ["kilometar na sat", "kilometra na sat", "kilometara na sat"],
    "km/č": ["kilometar na čas", "kilometra na čas", "kilometara na čas"],
    "mph":  ["milja na sat", "milje na sat", "milja na sat"],
}

# Feminine units (need "jedna"/"dve" instead of "jedan"/"dva").
_SR_FEMININE_UNITS = {"s", "sec", "ms", "ft", "lb", "mph"}


class SerbianMeasurementHandler(SerbianBaseHandler, BaseMeasurementHandler):
    """Normalizes measurement units into Serbian spoken form.

    ``measurements.json`` stores the genitive-plural (5+) form; for the
    common units in ``_SR_UNIT_FORMS`` the declined form is selected via the
    Serbian numeral form rule (1 / 2-4 / 5+, with the 11-14 exception).
    Feminine units get gendered numerals ("jedna sekunda", "dve stope").
    Decimal quantities keep the 5+ form ("2,0l" -> "dva zarez nula litara").
    """

    def __init__(self) -> None:
        super().__init__()
        for key, info in self._units_map.items():
            info["_key"] = key

    def _format_number(
        self, whole: int, decimal_digits: str, unit_info: dict[str, Any]
    ) -> str:
        number_text = self._format_decimal(whole, decimal_digits)
        if not decimal_digits and unit_info.get("_key") in _SR_FEMININE_UNITS:
            number_text = re.sub(r"\bjedan\b", "jedna", number_text)
            number_text = re.sub(r"\bdva\b", "dve", number_text)
        return number_text

    def _select_unit_form(
        self, unit_info: dict[str, Any], whole: int, decimal_digits: str
    ) -> str:
        forms = _SR_UNIT_FORMS.get(unit_info.get("_key", ""))
        if forms and not decimal_digits:
            return forms[self._sr_numeral_form(whole)]
        return str(unit_info.get("text", ""))

    @staticmethod
    def _sr_numeral_form(n: int) -> int:
        """0 = singular (n ends in 1), 1 = paucal (ends in 2-4), 2 = 5+ —
        with the usual 11-14 exception ("jedanaest kilometara")."""
        if n % 10 == 1 and n % 100 != 11:
            return 0
        if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
            return 1
        return 2
