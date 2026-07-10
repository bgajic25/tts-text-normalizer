"""Italian base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import ItalianBaseHandler, safe_replacement``.
"""
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["ItalianBaseHandler", "safe_replacement"]


class ItalianBaseHandler(LanguageBaseHandler):
    """
    A base class for all Italian normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "it"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "virgola"
