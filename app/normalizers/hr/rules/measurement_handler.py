import re
from typing import Any

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import CroatianBaseHandler

# Nominative singular (1) / paucal (2-4) / genitive plural (5+) for the units
# whose measurements.json value is only the 5+ form.
_HR_UNIT_FORMS: dict[str, list[str]] = {
    "l":    ["litra",       "litre",       "litara"],
    "m":    ["metar",       "metra",       "metara"],
    "kg":   ["kilogram",    "kilograma",   "kilograma"],
    "mg":   ["miligram",    "miligrama",   "miligrama"],
    "km":   ["kilometar",   "kilometra",   "kilometara"],
    "cm":   ["centimetar",  "centimetra",  "centimetara"],
    "mm":   ["milimetar",   "milimetra",   "milimetara"],
    "ml":   ["mililitar",   "mililitra",   "mililitara"],
    "min":  ["minuta",      "minute",      "minuta"],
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
    "°":    ["stupanj",     "stupnja",     "stupnjeva"],
    "°C":   ["stupanj Celzijusa", "stupnja Celzijusa", "stupnjeva Celzijusa"],
    "°F":   ["stupanj Farenhajta", "stupnja Farenhajta", "stupnjeva Farenhajta"],
    "km/h": ["kilometar na sat", "kilometra na sat", "kilometara na sat"],
    "mph":  ["milja na sat", "milje na sat", "milja na sat"],
}

# Feminine units (need "jedna"/"dvije" instead of "jedan"/"dva").
_HR_FEMININE_UNITS = {"l", "min", "s", "sec", "ms", "ft", "lb", "mph"}


class CroatianMeasurementHandler(CroatianBaseHandler, BaseMeasurementHandler):
    """Normalizes measurement units into Croatian spoken form.

    ``measurements.json`` stores the genitive-plural (5+) form; for the
    common units in ``_HR_UNIT_FORMS`` the declined form is selected via the
    Croatian numeral form rule (1 / 2-4 / 5+, with the 11-14 exception).
    Feminine units get gendered numerals ("jedna sekunda", "dvije litre").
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
        if not decimal_digits and unit_info.get("_key") in _HR_FEMININE_UNITS:
            number_text = re.sub(r"\bjedan\b", "jedna", number_text)
            number_text = re.sub(r"\bdva\b", "dvije", number_text)
        return number_text

    def _select_unit_form(
        self, unit_info: dict[str, Any], whole: int, decimal_digits: str
    ) -> str:
        forms = _HR_UNIT_FORMS.get(unit_info.get("_key", ""))
        if forms and not decimal_digits:
            return forms[self._hr_numeral_form(whole)]
        return str(unit_info.get("text", ""))
