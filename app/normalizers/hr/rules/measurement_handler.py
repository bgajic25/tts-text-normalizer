from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import CroatianBaseHandler


class MeasurementHandler(CroatianBaseHandler, BaseMeasurementHandler):
    """Normalizes measurement units into Croatian spoken form.

    Croatian ``measurements.json`` stores plain-string unit values (already
    in the spoken genitive-plural form), so no unit-form hooks are needed.
    """
