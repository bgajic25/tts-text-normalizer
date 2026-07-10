from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import PortugueseBaseHandler


class PortugueseMeasurementHandler(PortugueseBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Portuguese spoken form.

    measurements.json entries are dicts
    ``{"text": "...", "singular": "...", "gender": "m/f"}``; the numeral is
    gender-adjusted to agree with the unit ("uma libra", "duas polegadas").
    """

    def _format_number(self, whole: int, decimal_digits: str, unit_info: dict) -> str:
        number_text = self._format_decimal(whole, decimal_digits)
        return self._adjust_gender(number_text, unit_info.get("gender", "m"))
