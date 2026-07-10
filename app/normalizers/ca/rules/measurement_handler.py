from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import CatalanBaseHandler


class CatalanMeasurementHandler(CatalanBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Catalan spoken form.

    measurements.json entries are dicts
    ``{"text": "...", "singular": "...", "gender": "m/f"}``; the numeral is
    gender-adjusted to agree with the unit ("una lliura", "dues polzades").
    """

    def _format_number(self, whole: int, decimal_digits: str, unit_info: dict) -> str:
        number_text = self._format_decimal(whole, decimal_digits)
        return self._adjust_gender(number_text, unit_info.get("gender", "m"))
