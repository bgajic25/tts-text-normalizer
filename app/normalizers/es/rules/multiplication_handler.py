from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import SpanishBaseHandler


class SpanishMultiplicationHandler(SpanishBaseHandler, BaseMultiplicationHandler):
    """
    Normalizes multiplication expressions like 5×10, 3x4, 9*9.
    Uses "por" (by/times), the standard Spanish multiplication word.
    """

    times_word = "por"
