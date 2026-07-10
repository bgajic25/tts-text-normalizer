from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import MalteseBaseHandler


class MalteseMultiplicationHandler(MalteseBaseHandler, BaseMultiplicationHandler):
    """
    Normalizes multiplication expressions like 5x10, 3x4, 9*9.
    Uses 'darba' (times) which is the Maltese multiplication word.

    Examples:
    - 5x10  -> ħamsa darba għaxra
    - 3x4   -> tlieta darba erbgħa
    """

    times_word = "darba"
