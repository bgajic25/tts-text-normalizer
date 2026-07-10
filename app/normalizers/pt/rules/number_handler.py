from app.normalizers.common.number_handler import BaseNumberHandler

from .base_handler import PortugueseBaseHandler


class PortugueseNumberHandler(PortugueseBaseHandler, BaseNumberHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    Uses "vírgula" as the spoken decimal separator; decimal digits are read
    individually: "3,05" -> "três vírgula zero cinco".
    """
