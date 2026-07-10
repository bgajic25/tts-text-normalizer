from app.normalizers.common.number_handler import BaseNumberHandler

from .base_handler import HungarianBaseHandler


class HungarianNumberHandler(HungarianBaseHandler, BaseNumberHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    This should be the LAST value handler in the chain for numbers.
    Handles both Hungarian format (1.000,50) and simple formats (1000, 1000.50).

    Decimal digits are read individually:
    "3,05" -> "három egész nulla öt".
    """
