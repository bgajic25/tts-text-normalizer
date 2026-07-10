from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import SlovenianBaseHandler


class SlovenianMultiplicationHandler(SlovenianBaseHandler, BaseMultiplicationHandler):
    """
    Normalizes multiplication expressions like 9x9, 5×100, or 9*9
    into "... krat ...".
    """

    times_word = "krat"
