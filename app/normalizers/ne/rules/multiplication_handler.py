from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import NepaliBaseHandler


class NepaliMultiplicationHandler(NepaliBaseHandler, BaseMultiplicationHandler):
    """
    Normalizes multiplication expressions like 2556×1179, 5×100, 9x9, 9*9
    into "... गुणा ...".
    """

    times_word = "गुणा"
