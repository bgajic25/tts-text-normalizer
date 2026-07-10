from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import ItalianBaseHandler


class ItalianMultiplicationHandler(ItalianBaseHandler, BaseMultiplicationHandler):
    """
    Normalizes multiplication expressions like 2556×1179, 5×100, 9x9, 9*9
    into "... per ..." (the Italian multiplication word — current behavior,
    kept on purpose).
    """

    times_word = "per"
