"""Slovenian base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import SlovenianBaseHandler, safe_replacement``.
"""
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["SlovenianBaseHandler", "safe_replacement"]


class SlovenianBaseHandler(LanguageBaseHandler):
    """
    A base class for all Slovenian normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "sl"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "vejica"

    #: Slovenian groups thousands with a space/NBSP ("35 000", "1 000 000") —
    #: it is the standard orthography, so the number/measurement patterns
    #: must read the group as ONE number instead of "petintrideset nič".
    #: Accepted cost: two space-separated 3-digit numbers ("Sobi 101 202")
    #: now read as one grouped number.
    space_grouped_thousands = True
