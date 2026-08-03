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

    #: French groups thousands with a space/NBSP ("35 000", "1 234,56") —
    #: the official typographic convention, so the number/measurement
    #: patterns must read the group as one number instead of "trente cinq
    #: zéro". Accepted cost: two space-separated 3-digit numbers
    #: ("Chambres 101 202") now read as one grouped number.
    space_grouped_thousands = True

    #: Vowel-initial words that nevertheless refuse elision, like
    #: aspirated-h words do: the number words this normalizer can emit
    #: are disjunctive ("de onze", "le huit" — never "d'onze"), and so is
    #: the semi-consonant y of "yen" ("de yens", never "d'yens").
    _NON_ELIDING_WORDS = frozenset(
        {"huit", "huitième", "onze", "onzième", "yen", "yens"}
    )

    _VOWELS = frozenset("aeiouyàâéèêëïîôùûüœ")

    @staticmethod
    def _adjust_gender(num_word: str, gender: str) -> str:
        """Feminine agreement of "un" in spelled-out numbers
        ("vingt et un" → "vingt et une" before a feminine noun)."""
        if gender == "f":
            num_word = re.sub(r"\bet un\b", "et une", num_word)
            num_word = re.sub(r"\bun\b", "une", num_word)
        return num_word

    @classmethod
    def _elide_de(cls, phrase: str) -> str:
        """Prepends "de" with elision: "euros" → "d'euros", "dollars" →
        "de dollars", but "onze" → "de onze" (non-eliding words)."""
        first = phrase.split(maxsplit=1)[0].lower() if phrase else ""
        if first not in cls._NON_ELIDING_WORDS and first[:1] in cls._VOWELS:
            return f"d'{phrase}"
        return f"de {phrase}"
