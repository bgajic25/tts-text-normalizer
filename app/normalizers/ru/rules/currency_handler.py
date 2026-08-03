import logging
import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import RussianBaseHandler

logger = logging.getLogger(__name__)

# Feminine currency-unit names (all three agreement forms of each): the
# numeral directly before them must be одна/две, not один/два
# ("две копейки", "двадцать одна иена").
_FEMININE_UNIT_NAMES = frozenset({
    "копейка", "копейки", "копеек",
    "иена", "иены", "иен",
    "рупия", "рупии", "рупий",
    "куна", "куны", "кун",
    "пара", "пары", "пар",
    "липа", "липы", "лип",
    "пайса", "пайсы", "пайс",
})


class RussianCurrencyHandler(RussianBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1.234,56, 1 234,56 ₽-style spaced
    amounts, or 500 RSD.

    Extends the common pattern with space/NBSP-grouped thousands, the ruble
    (₽/RUB) and the regionally relevant HRK, HUF, INR, RSD and Ft codes.
    ``currencies.json`` arrays hold 6 forms: [major x3, minor x3] selected
    via the Russian numeral agreement rule (``_ru_numeral_form``), with
    одна/две gender agreement for the feminine unit names. Scaled amounts
    ("$1,5 миллиона") keep the scale word as written and take the genitive
    plural of the currency name.
    """

    conjunction = "и"

    scale_words = (
        "миллион", "миллиона", "миллионов",
        "миллиард", "миллиарда", "миллиардов",
    )

    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿|₽)[ \s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[ \u00A0.,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?<!\d)(?<!\d[.,])(?<!\d[ \u00A0])"
        r"(?P<suffix_amount>\d{1,3}(?:[ \u00A0.,]\d{3})*(?:[.,]\d{1,2})?"
        r"|\d+(?:[.,]\d{1,2})?)[ \s]*"
        r"(?P<suffix_code>RUB\b|RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b|BTC\b|Ft\b|[€$£¥₹₿₽])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "₽": "RUB", "RUB": "RUB", "RSD": "RSD", "HRK": "HRK", "HUF": "HUF",
        "EUR": "EUR", "USD": "USD", "GBP": "GBP", "JPY": "JPY", "INR": "INR",
        "CHF": "CHF", "BTC": "BTC", "Ft": "HUF",
    }

    def _replace_scale(self, match: re.Match[str]) -> str:
        """"$1,5 миллиона" -> "один запятая пять миллиона долларов".

        Overrides the shared shape (``number scale names[1]``): after any
        scale word Russian takes the genitive PLURAL of the currency name
        (``names[2]``), and the scale word itself is kept as written —
        users already write the agreeing form ("2 миллиона", "5 миллионов").
        """
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            number_text = self._format_decimal(*self._parse_amount(amount_str))
            return f"{number_text} {scale} {names[2]}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        name = self._select_major_name(value, names)
        return f"{self._agree_numeral(value, name)} {name}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        name = self._select_minor_name(value, names)
        return f"{self._agree_numeral(value, name)} {name}"

    def _select_major_name(self, value: int, names: Sequence[str]) -> str:
        return names[self._ru_numeral_form(value) - 1]

    def _select_minor_name(self, value: int, names: Sequence[str]) -> str:
        return names[self._ru_numeral_form(value) + 2]

    def _agree_numeral(self, value: int, name: str) -> str:
        """Cardinal with gender agreement: feminine unit names flip a final
        один/два to одна/две ("1,02 ₽" -> "один рубль и две копейки")."""
        text = self._to_cardinal(value)
        if name.split()[0] in _FEMININE_UNIT_NAMES:
            text = re.sub(r"\bодин$", "одна", text)
            text = re.sub(r"\bдва$", "две", text)
        return text
