import re

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import PolishBaseHandler

# Nominative singular / nominative plural (2-4) / genitive plural (5+)
# for the units whose measurements.json value is only the 5+ form.
_PL_UNIT_FORMS: dict[str, list[str]] = {
    "l":    ["litr",          "litry",          "litrów"],
    "m":    ["metr",          "metry",          "metrów"],
    "kg":   ["kilogram",      "kilogramy",      "kilogramów"],
    "mg":   ["miligram",      "miligramy",      "miligramów"],
    "km":   ["kilometr",      "kilometry",      "kilometrów"],
    "cm":   ["centymetr",     "centymetry",     "centymetrów"],
    "mm":   ["milimetr",      "milimetry",      "milimetrów"],
    "ml":   ["mililitr",      "mililitry",      "mililitrów"],
    "h":    ["godzina",       "godziny",        "godzin"],
    "min":  ["minuta",        "minuty",         "minut"],
    "s":    ["sekunda",       "sekundy",        "sekund"],
    "ms":   ["milisekunda",   "milisekundy",    "milisekund"],
    "Nm":   ["niutonometr",   "niutonometry",   "niutonometrów"],
}

_PL_FEMININE_UNITS = {"h", "min", "s", "ms"}


class PolishMeasurementHandler(PolishBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Polish spoken form.

    measurements.json stores the genitive plural (5+) form; for the common
    units in ``_PL_UNIT_FORMS`` the correct declined form is selected via
    the Polish numeral form rule (1 / 2-4 / 5+). Feminine time units get
    gendered numerals ("jedna godzina", "dwie minuty").
    """

    def __init__(self) -> None:
        super().__init__()
        for key, info in self._units_map.items():
            info["_key"] = key

    def _format_number(self, whole: int, decimal_digits: str, unit_info: dict) -> str:
        number_text = self._format_decimal(whole, decimal_digits)
        if unit_info.get("_key") in _PL_FEMININE_UNITS:
            number_text = re.sub(r"\bjeden\b", "jedna", number_text)
            number_text = re.sub(r"\bdwa\b", "dwie", number_text)
        return number_text

    def _select_unit_form(
        self, unit_info: dict, whole: int, decimal_digits: str
    ) -> str:
        forms = _PL_UNIT_FORMS.get(unit_info.get("_key", ""))
        # A decimal part of all zeros ("2,0") still counts as a whole value
        # for form selection, mirroring the previous behavior.
        dec_is_zero = not decimal_digits or decimal_digits.strip("0") == ""
        if forms and dec_is_zero:
            return forms[self._pl_numeral_form(whole) - 1]
        return str(unit_info.get("text", ""))
