import re

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import RussianBaseHandler

# Feminine units (need две/одна instead of два/один in the decimal part)
_RU_FEMININE_UNITS = {'s', 'ms', 'min'}

# Units with 3-form agreement: [nominative, genitive_singular, genitive_plural]
_RU_UNIT_FORMS: dict[str, list[str]] = {
    "l":    ["литр",       "литра",       "литров"],
    "m":    ["метр",       "метра",       "метров"],
    "kg":   ["килограмм",  "килограмма",  "килограммов"],
    "mg":   ["миллиграмм", "миллиграмма", "миллиграммов"],
    "km":   ["километр",   "километра",   "километров"],
    "cm":   ["сантиметр",  "сантиметра",  "сантиметров"],
    "mm":   ["миллиметр",  "миллиметра",  "миллиметров"],
    "s":    ["секунда",    "секунды",     "секунд"],
    "ms":   ["миллисекунда", "миллисекунды", "миллисекунд"],
    "min":  ["минута",     "минуты",      "минут"],
    "h":    ["час",        "часа",        "часов"],
    "ml":   ["миллилитр",  "миллилитра",  "миллилитров"],
    "Nm":   ["ньютон-метр", "ньютон-метра", "ньютон-метров"],
    "V":    ["вольт",      "вольта",      "вольт"],
    "A":    ["ампер",      "ампера",      "ампер"],
}


class MeasurementHandler(RussianBaseHandler, BaseMeasurementHandler):
    """Normalizes measurement units into Russian spoken form.

    Adds 3-form numeral agreement for the units in ``_RU_UNIT_FORMS`` (whole
    quantities only — decimal quantities keep the default form, exactly like
    the pre-migration handler) and feminine gender agreement (одна/две) for
    the decimal digits of the units in ``_RU_FEMININE_UNITS``.
    """

    # Russian text is Cyrillic, so a stray Latin letter next to a number
    # ("65 W", "2,6 s") is unambiguously a unit — spaced matching is safe.
    allow_spaced_single_letter_units = True

    def __init__(self) -> None:
        super().__init__()
        for key, forms in _RU_UNIT_FORMS.items():
            info = self._units_map.get(key)
            if info is not None:
                info["forms"] = forms
        for key in _RU_FEMININE_UNITS:
            info = self._units_map.get(key)
            if info is not None:
                info["feminine"] = True

    def _format_number(self, whole: int, decimal_digits: str, unit_info: dict) -> str:
        if not decimal_digits:
            return self._to_cardinal(whole)
        whole_text = self._to_cardinal(whole)
        dec_text = self._spell_digits(decimal_digits)
        if unit_info.get("feminine"):
            dec_text = re.sub(r'\bодин\b', 'одна', dec_text)
            dec_text = re.sub(r'\bдва\b', 'две', dec_text)
        return f"{whole_text} {self.decimal_word} {dec_text}"

    def _select_unit_form(
        self, unit_info: dict, whole: int, decimal_digits: str
    ) -> str:
        forms: list[str] | None = unit_info.get("forms")
        if forms and not decimal_digits:
            return forms[self._ru_numeral_form(whole) - 1]
        return str(unit_info.get("text", ""))
