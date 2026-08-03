from app.normalizers.common.number_handler import BaseNumberHandler

from .base_handler import CroatianBaseHandler


class CroatianNumberHandler(CroatianBaseHandler, BaseNumberHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    This should be the LAST value handler in the chain.

    Decimal digits are read individually:
    "3,05" -> "tri zarez nula pet".
    """
