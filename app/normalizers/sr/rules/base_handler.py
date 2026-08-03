"""Serbian base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import SerbianBaseHandler, safe_replacement``.
"""
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["SerbianBaseHandler", "safe_replacement"]


class SerbianBaseHandler(LanguageBaseHandler):
    """
    A base class for all Serbian normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "sr"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "zarez"

    #: Serbian groups thousands with a space/NBSP ("35 000", "1 000,50") —
    #: the standard orthography, so the number/measurement patterns must
    #: read the group as ONE number instead of "trideset pet nula".
    #: Accepted cost: two space-separated 3-digit numbers ("Sobe 101 202")
    #: now read as one grouped number.
    space_grouped_thousands = True

    def _to_cardinal(self, n: int) -> str:
        """Serbian cardinal with the "hiljadu" fix.

        num2words says "jedna hiljada" for 1000-1999; spoken Serbian uses
        "hiljadu" ("hiljadu dvesta" instead of "jedna hiljada dvesta").
        Previously duplicated in every concrete handler; now applied once
        here so every shared handler inherits it.
        """
        text = super()._to_cardinal(n)
        if text.startswith("jedna hiljada"):
            return text.replace("jedna hiljada", "hiljadu", 1)
        return text
