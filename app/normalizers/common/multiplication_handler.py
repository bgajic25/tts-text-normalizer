"""Shared multiplication-expression handler (2556x1179, 5×100, 9*9)."""
import re

from .base_handler import LanguageBaseHandler, safe_replacement


class BaseMultiplicationHandler(LanguageBaseHandler):
    """
    Normalizes multiplication expressions between two integers.

    Supports the operators ``×``, ``x``, ``X`` and ``*`` with optional
    spaces around them ("2556×1179", "9x9", "9 * 9").

    Subclasses set the class attribute ``times_word`` (e.g. "times", "mal",
    "fois", "puta").
    """

    pattern = re.compile(r"\b(\d+)\s*[xX×*]\s*(\d+)\b")

    times_word: str = ""

    @safe_replacement
    def _replace(self, first_num_str: str, second_num_str: str) -> str:
        first_text = self._to_cardinal(int(first_num_str))
        second_text = self._to_cardinal(int(second_num_str))
        parts = [first_text, self.times_word, second_text]
        return " ".join(p for p in parts if p)
