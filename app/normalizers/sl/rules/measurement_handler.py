import re

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import SlovenianBaseHandler

# Units with Slovenian singular/dual/plural agreement.
# measurements.json stores the plural (default) form; these override it for
# whole quantities ending in 1 (singular) or 2 (dual).
_SL_UNIT_FORMS: dict[str, list[str]] = {
    "l":    ["liter",         "litra",          "litrov"],
    "m":    ["meter",         "metra",          "metrov"],
    "kg":   ["kilogram",      "kilograma",      "kilogramov"],
    "mg":   ["miligram",      "miligrama",      "miligramov"],
    "km":   ["kilometer",     "kilometra",      "kilometrov"],
    "cm":   ["centimeter",    "centimetra",     "centimetrov"],
    "mm":   ["milimeter",     "milimetra",      "milimetrov"],
    "ml":   ["mililiter",     "mililitra",      "mililitrov"],
    "h":    ["ura",           "uri",            "ur"],
    "min":  ["minuta",        "minuti",         "minut"],
    "s":    ["sekunda",       "sekundi",        "sekund"],
    "ms":   ["milisekunda",   "milisekundi",    "milisekund"],
    "Nm":   ["njutonmeter",   "njutonmetra",    "njutonmetrov"],
}


class SlovenianMeasurementHandler(SlovenianBaseHandler, BaseMeasurementHandler):
    """Normalizes measurement units into Slovenian spoken form.

    Adds singular/dual/plural agreement for the units in ``_SL_UNIT_FORMS``
    (whole quantities only — decimal quantities keep the default plural
    form, exactly like the pre-migration handler), plus gender agreement
    of a final "ena"/"dve" with masculine units ("en kilometer",
    "dva kilometra").
    """

    def __init__(self) -> None:
        super().__init__()
        for key, forms in _SL_UNIT_FORMS.items():
            info = self._units_map.get(key)
            if info is not None:
                info["forms"] = forms

    def _format_number(
        self, whole: int, decimal_digits: str, unit_info: dict
    ) -> str:
        number_text = self._format_decimal(whole, decimal_digits)
        forms: list[str] | None = unit_info.get("forms")
        if forms and not decimal_digits and not forms[0].endswith("a"):
            # Masculine unit: num2words' counting forms "ena"/"dve" must
            # agree with the noun ("en kilometer", "dva kilometra").
            # Feminine units (minuta, sekunda — singular ends in "a")
            # already match and stay untouched.
            last_two = whole % 100
            if last_two == 1:
                number_text = re.sub(r"\bena$", "en", number_text)
            elif last_two == 2:
                number_text = re.sub(r"\bdve$", "dva", number_text)
        return number_text

    def _select_unit_form(
        self, unit_info: dict, whole: int, decimal_digits: str
    ) -> str:
        forms: list[str] | None = unit_info.get("forms")
        if forms and not decimal_digits:
            last_two = whole % 100
            if last_two == 1:
                return forms[0]
            if last_two == 2:
                return forms[1]
            return forms[2]
        return str(unit_info.get("text", ""))
