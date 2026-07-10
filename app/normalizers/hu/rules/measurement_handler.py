from typing import Any

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import HungarianBaseHandler


class HungarianMeasurementHandler(HungarianBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Hungarian spoken form.
    Examples:
    - 7,5 l/100km → hét egész öt liter per száz kilométer
    - 120 m² → százhúsz négyzetméter
    - 25°C → huszonöt Celsius-fok
    - 12% → tizenkét százalék (attributive "két", not "kettő")

    Hungarian unit names in data/measurements.json are number-invariant,
    so no singular hook is needed.
    """

    def _format_number(
        self, whole: int, decimal_digits: str, unit_info: dict[str, Any]
    ) -> str:
        if decimal_digits:
            # Digit-by-digit decimals keep the standalone form
            # ("négy egész kettő másodperc").
            return super()._format_number(whole, decimal_digits, unit_info)
        return self._attributive(self._to_cardinal(whole))
