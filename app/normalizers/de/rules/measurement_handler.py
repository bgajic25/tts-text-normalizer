from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import GermanBaseHandler


class GermanMeasurementHandler(GermanBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into German spoken form.
    Examples:
    - 7,5 l/100km → sieben Komma fünf Liter pro hundert Kilometer
    - 120 m² → einhundertzwanzig Quadratmeter
    - 25°C → fünfundzwanzig Grad Celsius

    German unit names in data/measurements.json are number-invariant
    ("Kilometer" is both singular and plural), so no singular hook is needed.
    """
