from app.normalizers.common.number_handler import BaseNumberHandler

from .base_handler import PolishBaseHandler


class PolishNumberHandler(PolishBaseHandler, BaseNumberHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    Uses "przecinek" as the spoken decimal separator; decimal digits are
    read individually: "3,05" -> "trzy przecinek zero pięć".
    """
