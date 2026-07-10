from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import CatalanBaseHandler


class CatalanMultiplicationHandler(CatalanBaseHandler, BaseMultiplicationHandler):
    """Normalizes multiplication expressions like 9x9 into "nou per nou"."""

    times_word = "per"
