from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import EnglishBaseHandler


class EnglishMeasurementHandler(EnglishBaseHandler, BaseMeasurementHandler):
    """Normalizes measurement units into English spoken form."""

    def _singularize(self, unit_text: str) -> str:
        """English data stores plural unit names; derive the singular."""
        if unit_text == "feet":
            return "foot"
        if unit_text.endswith("ches"):
            return unit_text[:-2]
        if (
            unit_text.endswith("s")
            and not unit_text.endswith("ss")
            and " " not in unit_text
        ):
            return unit_text[:-1]
        return unit_text
