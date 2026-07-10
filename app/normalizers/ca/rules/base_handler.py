"""Catalan base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import CatalanBaseHandler, safe_replacement``.
"""
import re
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["CatalanBaseHandler", "safe_replacement"]


class CatalanBaseHandler(LanguageBaseHandler):
    """
    A base class for all Catalan normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "ca"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "coma"

    @staticmethod
    def _adjust_gender(num_word: str, gender: str) -> str:
        """Catalan gender agreement: dos -> dues, un -> una (feminine)."""
        if gender == "f":
            num_word = re.sub(r"\bdos\b", "dues", num_word)
            num_word = re.sub(r"\bun\b", "una", num_word)
        return num_word
