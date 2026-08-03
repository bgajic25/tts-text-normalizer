"""Polish base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import PolishBaseHandler, safe_replacement``.

Also hosts the Polish-specific grammar helpers shared by the date and year
handlers: ``_pl_numeral_form`` (nominative sg / nominative pl 2-4 /
genitive pl 5+) and the ordinal case converters
``_ordinal_to_genitive`` / ``_ordinal_to_locative``.
"""
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["PolishBaseHandler", "safe_replacement"]


class PolishBaseHandler(LanguageBaseHandler):
    """
    A base class for all Polish normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "pl"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "przecinek"

    #: Polish groups thousands with a space/NBSP ("35 000", "1 000,50") —
    #: the standard orthography (PWN), so the number/measurement patterns
    #: must read the group as ONE number instead of "trzydzieści pięć zero".
    #: Accepted cost: two space-separated 3-digit numbers ("Pokoje 101 202")
    #: now read as one grouped number.
    space_grouped_thousands = True

    @staticmethod
    def _pl_numeral_form(n: int) -> int:
        """Returns 1 (nom sg), 2 (nom pl 2-4), or 3 (gen pl 5+)."""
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

    # --- Ordinal case conversion (years) ---------------------------------
    #
    # num2words produces year ordinals whose TRAILING one or two words are
    # ordinal adjectives while the leading words stay cardinal:
    #   2023 -> "dwa tysiące dwudziesty trzeci"
    #   1989 -> "tysiąc dziewięćset osiemdziesiąty dziewiąty"
    # EVERY trailing ordinal word must be inflected, not just the last one
    # (grammar fix: "dwa tysiące dwudziestego trzeciego roku", previously
    # the mixed-case "dwa tysiące dwudziesty trzeciego roku" was produced).
    # The inflection loop walks words right-to-left and stops at the first
    # word that does not carry an ordinal-adjective ending (the cardinal
    # part: "tysiące", "dziewięćset", ...).

    @staticmethod
    def _genitive_word(word: str) -> str | None:
        """Genitive of one ordinal adjective, or None if not an ordinal."""
        if word.endswith("ty"):
            return word[:-2] + "tego"
        if word.endswith("my"):
            return word[:-2] + "mego"
        if word.endswith("wy"):
            return word[:-2] + "wego"
        if word.endswith("ny"):
            return word[:-2] + "nego"
        if word.endswith("szy"):
            return word[:-1] + "ego"
        if word.endswith("ci"):
            return word[:-2] + "ciego"
        if word.endswith("i"):
            return word[:-1] + "iego"
        if word.endswith("y"):
            return word[:-1] + "ego"
        return None

    @staticmethod
    def _locative_word(word: str) -> str | None:
        """Locative of one ordinal adjective, or None if not an ordinal."""
        if word.endswith("ty"):
            return word[:-2] + "tym"
        if word.endswith("my"):
            return word[:-2] + "mym"
        if word.endswith("wy"):
            return word[:-2] + "wym"
        if word.endswith("ny"):
            return word[:-2] + "nym"
        if word.endswith("szy"):
            return word[:-1] + "ym"
        if word.endswith("ci"):
            return word[:-2] + "cim"
        if word.endswith("i"):
            return word[:-1] + "im"
        if word.endswith("y"):
            return word[:-1] + "ym"
        return None

    @classmethod
    def _ordinal_to_genitive(cls, text: str) -> str:
        """Polish ordinal nominative -> genitive, inflecting every trailing
        ordinal word: "dwa tysiące dwudziesty trzeci" ->
        "dwa tysiące dwudziestego trzeciego"."""
        words = text.split()
        for i in range(len(words) - 1, -1, -1):
            inflected = cls._genitive_word(words[i])
            if inflected is None:
                break
            words[i] = inflected
        return " ".join(words)

    @classmethod
    def _ordinal_to_locative(cls, text: str) -> str:
        """Polish ordinal nominative -> locative, inflecting every trailing
        ordinal word: "dwa tysiące dwudziesty trzeci" ->
        "dwa tysiące dwudziestym trzecim"."""
        words = text.split()
        for i in range(len(words) - 1, -1, -1):
            inflected = cls._locative_word(words[i])
            if inflected is None:
                break
            words[i] = inflected
        return " ".join(words)
