from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import CroatianBaseHandler


class CroatianMultiplicationHandler(CroatianBaseHandler, BaseMultiplicationHandler):
    """
    Normalizes multiplication expressions like 9x9, 5×100, or 9*9
    into "... puta ...".
    """

    times_word = "puta"
