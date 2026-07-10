from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import SerbianBaseHandler


class MeasurementHandler(SerbianBaseHandler, BaseMeasurementHandler):
    """Normalizes measurement units into Serbian spoken form.

    Serbian ``measurements.json`` stores plain-string unit values (already
    in the spoken genitive-plural form), so no unit-form hooks are needed.
    """
