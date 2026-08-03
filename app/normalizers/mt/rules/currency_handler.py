import logging
import re
from collections.abc import Sequence

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import MalteseBaseHandler, scale_phrase

logger = logging.getLogger(__name__)


def _one_numeral(names: Sequence[str], gender_index: int) -> str:
    """Postposed "one" (wieħed/waħda), agreeing with the gender field of
    currencies.json (defaults to masculine when the field is absent)."""
    gender = names[gender_index] if len(names) > gender_index else "m"
    return "waħda" if gender == "f" else "wieħed"

# Scale-word number agreement (Semitic counting): 2-10 take the plural
# ("żewġ miljuni"), 1 and 11+ take the singular ("miljun", "ħdax-il miljun").
_SCALE_SINGULAR = {"miljuni": "miljun", "biljuni": "biljun"}
_SCALE_PLURAL = {"miljun": "miljuni", "biljun": "biljuni"}


class MalteseCurrencyHandler(MalteseBaseHandler, BaseCurrencyHandler):
    """
    Normalizes currency formats like EUR 1.234,56, $500, 1.234,56 EUR.

    Uses 'u' to connect major and minor currency units.

    currencies.json format per entry:
      [major_sing, major_pl, minor_sing, minor_pl, gender_major, gender_minor]
    The first four indices match the common convention, so name selection
    comes straight from BaseCurrencyHandler; the gender fields drive the
    postposed numeral for exactly 1 ("ewro wieħed", "lira sterlina waħda").

    Maltese counted-noun grammar for the exact amounts 1 and 100:
    - 1 puts wieħed/waħda AFTER the noun ("€1" -> "ewro wieħed",
      "€2,01" -> "tnejn ewro u ċenteżmu wieħed");
    - 100 is the construct "mitt" + SINGULAR noun ("€100" -> "mitt ewro",
      never "mija ewro").

    Cents come from the first two decimal digits right-padded with zero
    ("€1,5" -> 50 ċenteżmi), per the common cents semantics.
    """

    conjunction = "u"

    #: "miljun"/"biljun" between amount and currency marker:
    #: "€1,5 miljun" -> "wieħed virgola ħamsa miljun ewro".
    scale_words = ("miljun", "miljuni", "biljun", "biljuni")

    # Superset of the common pattern: also accepts HRK, HUF, INR and Ft
    # suffix codes (kept from the pre-migration Maltese handler).
    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[\u00A0\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?<!\d)(?<!\d[.,])(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
        r"[\u00A0\s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b"
        r"|BTC\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "HRK": "HRK", "HUF": "HUF", "EUR": "EUR", "USD": "USD",
        "GBP": "GBP", "JPY": "JPY", "INR": "INR", "CHF": "CHF", "BTC": "BTC",
        "Ft": "HUF",
    }

    def _replace_scale(self, match: re.Match[str]) -> str:
        """Like the shared version, but with Maltese counting grammar:
        - adnominal numerals before the scale word ("$2 miljuni" ->
          "żewġ miljuni dollaru", not "tnejn miljuni dollari"); 1 drops
          the numeral entirely ("€1 miljun" -> "miljun ewro");
        - the scale word agrees with the number (plural for 2-10,
          singular for 1 and 11+, teens with "-il": "ħdax-il miljun");
        - the currency noun after miljun/biljun is SINGULAR, like after
          "mija" and "elf" ("50 miljun dollaru"), not the shared plural.
        Decimal amounts keep the shared digits reading with the scale word
        as written ("€1,5 miljun" -> "wieħed virgola ħamsa miljun ewro")."""
        try:
            symbol = match.group("sym") or match.group("sym2")
            amount_str = match.group("amt") or match.group("amt2")
            scale = match.group("scale") or match.group("scale2")
            names = self._currency_names[self._symbol_map[symbol]]
            whole, decimal_digits = self._parse_amount(amount_str)
            if decimal_digits:
                number_text = self._format_decimal(whole, decimal_digits)
                return f"{number_text} {scale} {names[0]}"
            singular = _SCALE_SINGULAR.get(scale, scale)
            plural = _SCALE_PLURAL.get(scale, scale)
            # Same counted-noun agreement as the spelled-out scales in
            # _maltese_cardinal ("żewġ miljuni", "tliet miljuni",
            # "ħdax-il miljun", "tliet mitt miljun"); miljuni/biljuni are
            # consonant-initial, so no -t construct ("tlitt") here.
            amount = scale_phrase(whole, singular, plural, f"żewġ {plural}")
            return f"{amount} {names[0]}"
        except Exception as e:  # non-blocking contract: never crash
            logger.warning(
                f"Failed to normalize scaled currency '{match.group(0)}' "
                f"using {self.__class__.__name__}. Error: {e}."
            )
            return match.group(0)

    def _format_major(self, value: int, names: Sequence[str]) -> str:
        """Counted-noun grammar for 1 ("ewro wieħed") and 100 ("mitt ewro")."""
        if value == 1:
            return f"{names[0]} {_one_numeral(names, 4)}"
        if value == 100:
            return f"mitt {names[0]}"
        return super()._format_major(value, names)

    def _format_minor(self, value: int, names: Sequence[str]) -> str:
        """Counted-noun grammar for exactly 1 cent ("ċenteżmu wieħed")."""
        if value == 1:
            return f"{names[2]} {_one_numeral(names, 5)}"
        return super()._format_minor(value, names)
