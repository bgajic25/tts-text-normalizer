import re

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import NepaliBaseHandler


class NepaliCurrencyHandler(NepaliBaseHandler, BaseCurrencyHandler):
    """
    Normalizes currency formats like €1.234,56, $500, 500 NPR.

    Nepali currency nouns do not inflect for number (every currencies.json
    entry has singular == plural), so the base name-selection hooks already
    reproduce the old always-names[0]/names[2] behavior. Major and minor
    parts are joined with a bare space — Nepali uses NO conjunction word:
    "एक युरो पचास सेन्ट".

    Cents come from the first two decimal digits right-padded with zero
    ("₹1,5" -> 50 पैसा), per the common cents semantics.
    """

    # No conjunction word between major and minor parts (see _replace).
    conjunction = ""

    #: South Asian scale words between amount and currency marker:
    #: "$1,5 अर्ब" -> "एक दशमलव पाँच अर्ब डलर". The shared
    #: "number scale major-name" shape is grammatical Nepali as-is
    #: (the currency noun does not inflect), so ``_replace_scale``
    #: needs no override.
    scale_words = ("लाख", "करोड", "अर्ब")

    # Superset of the common pattern: also accepts NPR, HRK, HUF, INR and
    # Ft suffix codes (kept from the pre-migration Nepali handler).
    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[\u00A0\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?<!\d)(?<!\d[.,])(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
        r"[\u00A0\s]*"
        r"(?P<suffix_code>RSD\b|HRK\b|HUF\b|INR\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b"
        r"|BTC\b|NPR\b|Ft\b|[€$£¥₹₿])"
    )

    symbol_map = {
        "€": "EUR", "$": "USD", "£": "GBP", "¥": "JPY", "₹": "INR", "₿": "BTC",
        "RSD": "RSD", "HRK": "HRK", "HUF": "HUF", "EUR": "EUR", "USD": "USD",
        "GBP": "GBP", "JPY": "JPY", "INR": "INR", "CHF": "CHF", "BTC": "BTC",
        "NPR": "NPR", "Ft": "HUF",
    }

    def _replace(self, match: re.Match[str]) -> str:
        # The empty ``conjunction`` leaves a double space between the major
        # and minor parts — collapse it. The base ``_replace`` is already
        # @safe_replacement-wrapped, so this can never raise.
        return " ".join(super()._replace(match).split())
