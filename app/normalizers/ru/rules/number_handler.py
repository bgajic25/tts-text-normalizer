from app.normalizers.common.number_handler import BaseNumberHandler

from .base_handler import RussianBaseHandler


class RussianNumberHandler(RussianBaseHandler, BaseNumberHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    This should be the LAST value handler in the chain.

    Decimal digits are read individually:
    "3,05" -> "три запятая ноль пять".
    """
