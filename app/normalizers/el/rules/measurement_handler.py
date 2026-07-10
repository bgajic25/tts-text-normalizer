from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import GreekBaseHandler


class GreekMeasurementHandler(GreekBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Greek spoken form.

    The whole part of the number agrees in gender with the unit
    (``"gender"`` key in measurements.json): "25°C" ->
    "είκοσι πέντε βαθμοί Κελσίου" (masculine). Decimal digits are read
    individually and stay neuter: "3,5 km" -> "τρία κόμμα πέντε χιλιόμετρα".

    Greek text is written in the Greek script, so a bare Latin letter next
    to a number (e.g. "38 m") is never confusable with a Greek word the way
    it can be in Latin-script languages (Serbian "5 s njim" = "with him") —
    same reasoning as Russian's Cyrillic script. Single-letter units are
    therefore allowed to match spaced from the number, not just attached.
    """

    allow_spaced_single_letter_units = True

    def _format_number(self, whole: int, decimal_digits: str, unit_info: dict) -> str:
        whole_text = self._to_cardinal(whole, unit_info.get("gender", "n"))
        if not decimal_digits:
            return whole_text
        return f"{whole_text} {self.decimal_word} {self._spell_digits(decimal_digits)}"
