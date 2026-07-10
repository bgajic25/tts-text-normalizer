from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import FrenchBaseHandler


class FrenchMeasurementHandler(FrenchBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into French spoken form.

    Unit entries in data/measurements.json are dicts with "text",
    "singular" and "gender" keys. The gender drives feminine agreement of
    "un" in the whole part of the amount ("vingt et une minutes"); decimal
    digits are read individually and keep their citation form.
    """

    def _format_number(self, whole: int, decimal_digits: str, unit_info: dict) -> str:
        gender = unit_info.get("gender", "m")
        whole_text = self._adjust_gender(self._to_cardinal(whole), gender)
        if not decimal_digits:
            return whole_text
        return f"{whole_text} {self.decimal_word} {self._spell_digits(decimal_digits)}"
