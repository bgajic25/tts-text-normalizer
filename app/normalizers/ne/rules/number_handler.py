from app.normalizers.common.number_handler import BaseNumberHandler

from .base_handler import NepaliBaseHandler


class NepaliNumberHandler(NepaliBaseHandler, BaseNumberHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    This should be the LAST value handler in the chain for numbers.

    Decimal digits are read individually with "दशमलव" as the separator:
    "2.5"     -> "दुई दशमलव पाँच"
    "3.14159" -> "तीन दशमलव एक चार एक पाँच नौ"
    """
