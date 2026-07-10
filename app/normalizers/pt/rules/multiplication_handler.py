from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import PortugueseBaseHandler


class PortugueseMultiplicationHandler(PortugueseBaseHandler, BaseMultiplicationHandler):
    """Normalizes multiplication expressions like 9x9 into "nove vezes nove"."""

    times_word = "vezes"
