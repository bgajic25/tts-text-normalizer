from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import ItalianBaseHandler


class ItalianMeasurementHandler(ItalianBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Italian spoken form.
    Examples:
    - 7,5 l/100km → sette virgola cinque litri per cento chilometri
    - 120 m² → centoventi metri quadrati
    - 25°C → venticinque gradi Celsius

    The Italian unit data stores plural names only (no "singular" key), so
    the base's default unit-form selection keeps the plural for every count
    — the pre-migration behavior.
    """
