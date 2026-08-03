from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import RussianBaseHandler


class RussianMultiplicationHandler(RussianBaseHandler, BaseMultiplicationHandler):
    """
    Normalizes multiplication expressions like 9x9, 5×100, or 9*9
    into "... на ..." (dimension reading).
    """

    times_word = "на"
