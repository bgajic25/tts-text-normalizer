"""Hungarian base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import HungarianBaseHandler, safe_replacement``.
"""
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["HungarianBaseHandler", "safe_replacement"]


class HungarianBaseHandler(LanguageBaseHandler):
    """
    A base class for all Hungarian normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "hu"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "egész"

    #: Hungarian groups thousands with a space/NBSP from five digits up
    #: ("35 000", "1 000 000") — the academy (AkH.) orthography, so the
    #: number/measurement patterns must read the group as ONE number
    #: instead of "harmincöt nulla". Accepted cost: two space-separated
    #: 3-digit numbers ("Szobák 101 202") now read as one grouped number.
    space_grouped_thousands = True

    @staticmethod
    def _attributive(num_text: str) -> str:
        """Attributive form of a Hungarian numeral directly before a noun:
        final "kettő" becomes "két" ("tizenkét százalék", "huszonkét euró"
        — never "tizenkettő százalék"). All other numerals are unchanged."""
        if num_text.endswith("kettő"):
            return num_text[: -len("kettő")] + "két"
        return num_text
