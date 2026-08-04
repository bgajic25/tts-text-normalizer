"""Shared currency handler (€1,234.56 / 1.234,56€ / 500 USD)."""
import logging
import re
from collections.abc import Sequence

from .base_handler import LanguageBaseHandler, safe_replacement

logger = logging.getLogger(__name__)


class BaseCurrencyHandler(LanguageBaseHandler):
    """
    Normalizes currency amounts written with a prefix symbol ("€1,234.56"),
    a suffix symbol ("1.234,56€") or a suffix ISO code ("500 USD").

    Data: ``data/currencies.json`` maps a currency code to an array
    ``[major_singular, major_plural, minor_singular, minor_plural]``
    (languages with richer inflection may store longer arrays and override
    the ``_select_*_name`` hooks).

    CENTS SEMANTICS (bugfix locked in here): the decimal part is a string of
    digits and the first two digits are the cents, right-padded with zero:
    "€1.5"  -> 50 cents ("one euro and fifty cents")
    "€1.05" ->  5 cents ("one euro and five cents")

    Hooks for subclasses:
    - ``conjunction``: word between major and minor parts ("and", "i", "et").
    - ``pattern`` / ``symbol_map``: override for extra symbols/codes.
    - ``_select_major_name`` / ``_select_minor_name``: pick the grammatical
      form of the unit name (override for Slavic-style plural rules).
    - ``_format_major`` / ``_format_minor``: full control over "amount name"
      rendering (override for case/gender agreement of the numeral itself).
    - ``_format_zero``: rendering of a zero amount.

    If a language's grammar cannot fit these hooks, keep a custom
    ``_replace`` in the language package and subclass only
    ``LanguageBaseHandler``.
    """

    conjunction: str = "and"
    currencies_file: str = "currencies.json"

    #: Scale words ("million", "Milliarden", "milijardi", ...) recognized
    #: between an amount and its currency marker. When set, "$1.5 million"
    #: is read as "one point five million dollars" instead of the cents
    #: reading "one dollar and fifty cents million". Empty tuple = off.
    scale_words: tuple[str, ...] = ()

    # The (?<!\d)(?<!\d[.,]) guard before the suffix amount keeps the scan linear:
    # without it, every digit inside a long run is a fresh match attempt
    # whose \d+ backtracks to the end of the run (quadratic — measured ~8s
    # on 9,000 digits). It also stops an amount from starting mid-number.
    # The same guard exists in every language override of this pattern.
    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[\u00A0\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?<!\d)(?<!\d[.,])(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)[\u00A0\s]*"
        r"(?P<suffix_code>RSD\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b|BTC\b|[€$£¥₹₿])"
    )

    symbol_map: dict[str, str] = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "USD": "USD", "EUR": "EUR", "GBP": "GBP", "JPY": "JPY",
        "INR": "INR", "CAD": "CAD", "AUD": "AUD", "CHF": "CHF", "BTC": "BTC",
    }

    def __init__(self) -> None:
        # JSON shape: {"EUR": ["euro", "euros", "cent", "cents"], ...}
        self._currency_names: dict[str, list[str]] = self._load_json_data(
            self.currencies_file
        )
        self._symbol_map: dict[str, str] = dict(self.symbol_map)

        self._scale_pattern: re.Pattern[str] | None = None
        if self.scale_words:
            markers = sorted(self._symbol_map, key=len, reverse=True)
            marker_alt = "|".join(re.escape(m) for m in markers)
            # Longest-first so a dot-carrying abbreviation ("Mrd.") wins over
            # its dotless prefix ("Mrd") — otherwise the shorter branch
            # matches, its trailing (?!\w) passes on the ".", and the dot
            # leaks into the output as a false sentence break.
            scale_alt = "|".join(
                re.escape(w) for w in sorted(self.scale_words, key=len, reverse=True)
            )
            space = r"[ \u00A0]"
            # Same token as the plain amount, so a space-grouped amount is
            # not misread here ("35 000 milijuna \u20AC" -> "trideset pet NULA
            # milijuna eura"): this pattern runs BEFORE the main one, so a
            # narrower token would reintroduce the very bug the grouping
            # work fixed, in every space-grouping language.
            amount = self._number_token()
            # (?!\w), not \b: identical for letter-final scale words, but \b
            # can never match after an abbreviation's trailing dot ("Mrd.").
            self._scale_pattern = re.compile(
                rf"(?P<sym>{marker_alt}){space}*(?P<amt>{amount})"
                rf"{space}+(?P<scale>{scale_alt})(?!\w)"
                rf"|"
                rf"(?<!\d)(?<!\d[.,])(?<!\d{space})(?P<amt2>{amount})"
                rf"{space}+(?P<scale2>{scale_alt})"
                rf"{space}+(?P<sym2>{marker_alt})(?![\w])",
            )

    def _apply(self, text: str) -> str:
        if self._scale_pattern is not None:
            text = self._scale_pattern.sub(self._replace_scale, text)
        return super()._apply(text)

    def _replace_scale(self, match: re.Match[str]) -> str:
        """"$1.5 million" -> "one point five million dollars"."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            number_text = self._format_decimal(*self._parse_amount(amount_str))
            # A scaled amount is always plural ("1.5 million dollars").
            return f"{number_text} {scale} {names[1]}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    @safe_replacement
    def _replace(
            self,
            prefix_symbol: str | None,
            prefix_amount: str | None,
            suffix_amount: str | None,
            suffix_code: str | None,
    ) -> str:
        symbol = prefix_symbol or suffix_code
        amount_str = prefix_amount or suffix_amount

        if not symbol or not amount_str:
            raise ValueError("Invalid currency match")

        code = self._symbol_map[symbol]
        names = self._currency_names[code]

        whole_val, decimal_digits = self._parse_amount(amount_str)
        # First two decimal digits are the cents, right-padded with zero:
        # "1.5" -> 50 cents, "1.05" -> 5 cents.
        cents = int(decimal_digits[:2].ljust(2, "0")) if decimal_digits else 0

        if whole_val == 0 and cents == 0:
            return self._format_zero(names)

        result_parts = []
        if whole_val > 0:
            result_parts.append(self._format_major(whole_val, names))
        if cents > 0:
            result_parts.append(self._format_minor(cents, names))

        if len(result_parts) == 2:
            return f"{result_parts[0]} {self.conjunction} {result_parts[1]}"
        return result_parts[0]

    # --- Hooks -----------------------------------------------------------

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        return f"{self._to_cardinal(value)} {self._select_major_name(value, names)}"

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        return f"{self._to_cardinal(value)} {self._select_minor_name(value, names)}"

    def _select_major_name(self, value: int, names: Sequence[str]) -> str:
        return names[0] if value == 1 else names[1]

    def _select_minor_name(self, value: int, names: Sequence[str]) -> str:
        return names[2] if value == 1 else names[3]

    def _format_zero(self, names: Sequence[str]) -> str:
        return f"{self._to_cardinal(0)} {self._select_major_name(0, names)}"
