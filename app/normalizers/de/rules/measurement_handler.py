from typing import Any

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import GermanBaseHandler


class GermanMeasurementHandler(GermanBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into German spoken form.
    Examples:
    - 7,5 l/100km → sieben Komma fünf Liter pro hundert Kilometer
    - 120 m² → einhundertzwanzig Quadratmeter
    - 25°C → fünfundzwanzig Grad Celsius

    Most German unit names in data/measurements.json are number-invariant
    ("Kilometer" is both singular and plural). Units whose name IS plural
    ("Minuten", "Pferdestärken") carry a "singular" key (and "gender" for
    feminine nouns), which the shared ``_select_unit_form`` hook picks up.
    """

    def _format_number(
        self, whole: int, decimal_digits: str, unit_info: dict[str, Any]
    ) -> str:
        # German counts "eins" standalone but "ein"/"eine" before a noun:
        # "1 km" -> "ein Kilometer", "1 min" -> "eine Minute".
        if whole == 1 and not decimal_digits:
            return "eine" if unit_info.get("gender") == "f" else "ein"
        return super()._format_number(whole, decimal_digits, unit_info)
