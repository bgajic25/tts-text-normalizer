"""Portuguese base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import PortugueseBaseHandler, safe_replacement``.
"""
import re
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["PortugueseBaseHandler", "safe_replacement"]


class PortugueseBaseHandler(LanguageBaseHandler):
    """
    A base class for all Portuguese normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "pt"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "vírgula"

    @staticmethod
    def _adjust_gender(num_word: str, gender: str) -> str:
        """Portuguese gender agreement for the feminine: hundreds
        (duzentos -> duzentas, ...), dois -> duas, um -> uma."""
        if gender == "f":
            hundreds = [
                ("duzentos", "duzentas"), ("trezentos", "trezentas"),
                ("quatrocentos", "quatrocentas"), ("quinhentos", "quinhentas"),
                ("seiscentos", "seiscentas"), ("setecentos", "setecentas"),
                ("oitocentos", "oitocentas"), ("novecentos", "novecentas"),
            ]
            for masc, fem in hundreds:
                num_word = re.sub(rf"\b{masc}\b", fem, num_word)
            num_word = re.sub(r"\bdois\b", "duas", num_word)
            num_word = re.sub(r"\bum\b", "uma", num_word)
        return num_word
