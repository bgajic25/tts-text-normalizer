from app.normalizers.common.multiplication_handler import BaseMultiplicationHandler

from .base_handler import HungarianBaseHandler, safe_replacement


class HungarianMultiplicationHandler(HungarianBaseHandler, BaseMultiplicationHandler):
    """
    Normalizes multiplication expressions like 2556×1179, 5×100, 9x9, 9*9.
    Converts to: "kétezer-ötszázötvenhatszor ezeregyszázhetvenkilenc"

    Hungarian has no standalone "times" word: a multiplicative suffix
    (szor/szer/ször, chosen by vowel harmony) is attached to the first
    number, so this handler keeps its own ``_replace`` instead of using the
    ``times_word`` mechanism of the common base.
    """

    @safe_replacement
    def _replace(self, first_num_str: str, second_num_str: str) -> str:
        first_text = self._to_cardinal(int(first_num_str))
        second_text = self._to_cardinal(int(second_num_str))
        suffix = self._mult_suffix(first_text)

        return f"{first_text}{suffix} {second_text}"

    @staticmethod
    def _mult_suffix(word: str) -> str:
        """Return Hungarian multiplicative suffix (szor/szer/ször) based on
        vowel harmony."""
        front_rounded = set("öőüű")
        front_unrounded = set("eéií")
        for ch in reversed(word):
            c = ch.lower()
            if c in front_rounded:
                return "ször"
            if c in front_unrounded:
                return "szer"
            if c in "aáoóuú":
                return "szor"
        return "szor"
