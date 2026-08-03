"""Russian base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import RussianBaseHandler, safe_replacement``.
"""
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["RussianBaseHandler", "safe_replacement"]


class RussianBaseHandler(LanguageBaseHandler):
    """
    A base class for all Russian normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "ru"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "запятая"

    #: Russian groups thousands with a space/NBSP ("35 000", "1 000,50") —
    #: the orthographic standard (ГОСТ), so the number/measurement patterns
    #: must read the whole group as ONE number instead of "тридцать пять
    #: ноль". Accepted cost: two space-separated 3-digit numbers
    #: ("Комнаты 101 202") now read as one grouped number.
    space_grouped_thousands = True

    @staticmethod
    def _ru_numeral_form(n: int) -> int:
        """Russian numeral agreement form: 1, 2 or 3.

        1 -> nominative singular (1, 21, 31, ... but not 11)
        2 -> genitive singular   (2-4, 22-24, ... but not 12-14)
        3 -> genitive plural     (everything else, incl. 11-14)
        """
        abs_n = abs(n)
        last_two = abs_n % 100
        last_one = abs_n % 10
        if 11 <= last_two <= 14:
            return 3
        if last_one == 1:
            return 1
        if 2 <= last_one <= 4:
            return 2
        return 3
