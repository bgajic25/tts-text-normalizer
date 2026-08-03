from typing import Any

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import ItalianBaseHandler


class ItalianMeasurementHandler(ItalianBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Italian spoken form.
    Examples:
    - 7,5 l/100km → sette virgola cinque litri per cento chilometri
    - 120 m² → centoventi metri quadrati
    - 1 km → un chilometro (units with a "singular" key in the data)

    Units without a "singular" key in the data keep their plural name for
    every count — the pre-migration behavior.
    """

    def _format_number(
        self, whole: int, decimal_digits: str, unit_info: dict[str, Any]
    ) -> str:
        """A count of exactly 1 before a singular unit name is read with
        the apocopated "un" ("un chilometro"), never num2words' "uno"."""
        if whole == 1 and not decimal_digits and unit_info.get("singular"):
            return "un"
        return super()._format_number(whole, decimal_digits, unit_info)
