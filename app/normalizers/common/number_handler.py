"""Shared number handler: cardinals plus digit-by-digit decimals."""
import re

from .base_handler import LanguageBaseHandler, safe_replacement


class BaseNumberHandler(LanguageBaseHandler):
    """
    Normalizes generic numbers, including integers and decimals.
    This should be the LAST value handler in the chain (after dates,
    currencies, measurements have consumed their own numbers).

    Decimal digits are read INDIVIDUALLY:
    "3.05"    -> "three point zero five"
    "3.14159" -> "three point one four one five nine"

    Subclasses set ``decimal_word`` (usually on their language base handler)
    and, if needed, override ``_to_cardinal``.
    """

    def __init__(self) -> None:
        # Built per instance: the token shape depends on the language's
        # space_grouped_thousands flag.
        self.pattern = re.compile(rf"\b({self._number_token()})\b")

    @safe_replacement
    def _replace(self, num_str: str) -> str:
        whole_val, decimal_digits = self._parse_amount(num_str)
        # No decimals (including plain "0") -> cardinal of the whole part.
        return self._format_decimal(whole_val, decimal_digits)
