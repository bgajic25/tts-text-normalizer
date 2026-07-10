from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import MalteseBaseHandler


class MalteseMeasurementHandler(MalteseBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Maltese spoken form.
    Uses 'virgola' as the spoken decimal separator; decimal digits are
    read individually.

    NOTE (documented current behavior): counted nouns keep the plain
    cardinal + plural form ("5 km" -> "ħamsa kilometri"), not the idiomatic
    Maltese counted form ("ħames kilometri"). Exactly 1 with no decimals
    uses the unit's "singular" form from measurements.json.

    Examples:
    - 7,5 km  -> sebgħa virgola ħamsa kilometri
    - 25°C    -> ħamsa u għoxrin gradi Celsius
    """
