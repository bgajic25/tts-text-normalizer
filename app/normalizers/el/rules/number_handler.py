from app.normalizers.common.number_handler import BaseNumberHandler

from .base_handler import GreekBaseHandler


class GreekNumberHandler(GreekBaseHandler, BaseNumberHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    This should be the LAST value handler in the chain for numbers.

    Decimal digits are read individually:
    "2,5"  -> "δύο κόμμα πέντε"
    "3,05" -> "τρία κόμμα μηδέν πέντε"
    """
