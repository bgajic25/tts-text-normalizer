from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import SpanishBaseHandler


class SpanishMeasurementHandler(SpanishBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Spanish spoken form.

    measurements.json entries are dicts
    ``{"text": "...", "singular": "...", "gender": "m/f"}``; the numeral is
    gender-adjusted to agree with the unit ("una libra", "veintiuna libras").
    """

    def _format_number(self, whole: int, decimal_digits: str, unit_info: dict) -> str:
        number_text = self._format_decimal(whole, decimal_digits)
        return self._adjust_gender(number_text, unit_info.get("gender", "m"))
