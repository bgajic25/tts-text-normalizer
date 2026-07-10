"""Spanish base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import SpanishBaseHandler, safe_replacement``.
"""
import re
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["SpanishBaseHandler", "safe_replacement"]


class SpanishBaseHandler(LanguageBaseHandler):
    """
    A base class for all Spanish normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "es"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "coma"

    @staticmethod
    def _adjust_gender(num_word: str, gender: str) -> str:
        """
        Adjusts Spanish number words for grammatical gender agreement.

        Spanish numbers must agree with the gender of the following noun:
          - Masculine: "un euro", "veintiún euros", "doscientos euros"
          - Feminine:  "una libra", "veintiuna libras", "doscientas libras"

        Handles:
          - uno/veintiuno/treinta y uno -> un/veintiún/treinta y un  (m)
          - uno/veintiuno/treinta y uno -> una/veintiuna/treinta y una (f)
          - doscientos/trescientos/... -> doscientas/trescientas/...   (f only)
        """
        if gender == "f":
            hundreds = [
                ("doscientos", "doscientas"),
                ("trescientos", "trescientas"),
                ("cuatrocientos", "cuatrocientas"),
                ("quinientos", "quinientas"),
                ("seiscientos", "seiscientas"),
                ("setecientos", "setecientas"),
                ("ochocientos", "ochocientas"),
                ("novecientos", "novecientas"),
            ]
            for masc, fem in hundreds:
                num_word = re.sub(rf"\b{masc}\b", fem, num_word)
            num_word = re.sub(r"\bveintiun[oó]\b", "veintiuna", num_word)
            num_word = re.sub(r"\by uno\b", "y una", num_word)
            num_word = re.sub(r"\buno\b", "una", num_word)
        else:
            # Masculine: only "uno" forms need adjustment (accent on veintiuno)
            num_word = re.sub(r"\bveintiun[oó]\b", "veintiún", num_word)
            num_word = re.sub(r"\by uno\b", "y un", num_word)
            num_word = re.sub(r"\buno\b", "un", num_word)
        return num_word
