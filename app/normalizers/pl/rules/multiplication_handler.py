from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import PolishBaseHandler


class PolishMultiplicationHandler(PolishBaseHandler, BaseMultiplicationHandler):
    """Normalizes multiplication expressions like 9x9 into "dziewięć razy dziewięć"."""

    times_word = "razy"
