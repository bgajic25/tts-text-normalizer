"""French base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import FrenchBaseHandler, safe_replacement``.
"""
import re
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["FrenchBaseHandler", "safe_replacement"]


class FrenchBaseHandler(LanguageBaseHandler):
    """
    A base class for all French normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "fr"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "virgule"

    @staticmethod
    def _adjust_gender(num_word: str, gender: str) -> str:
        """Feminine agreement of "un" in spelled-out numbers
        ("vingt et un" → "vingt et une" before a feminine noun)."""
        if gender == "f":
            num_word = re.sub(r"\bet un\b", "et une", num_word)
            num_word = re.sub(r"\bun\b", "une", num_word)
        return num_word
