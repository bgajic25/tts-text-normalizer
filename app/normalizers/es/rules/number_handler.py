from app.normalizers.common.number_handler import BaseNumberHandler

from .base_handler import SpanishBaseHandler


class SpanishNumberHandler(SpanishBaseHandler, BaseNumberHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    Uses "coma" as the spoken decimal separator; decimal digits are read
    individually: "3,05" -> "tres coma cero cinco".
    """
