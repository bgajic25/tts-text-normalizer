from app.normalizers.common.number_handler import BaseNumberHandler

from .base_handler import EnglishBaseHandler


class EnglishNumberHandler(EnglishBaseHandler, BaseNumberHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    This should be the LAST value handler in the chain for numbers.

    Decimal digits are read individually:
    "3.05" -> "three point zero five".
    """
