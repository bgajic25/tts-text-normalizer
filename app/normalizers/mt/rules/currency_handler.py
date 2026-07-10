import re

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import MalteseBaseHandler


class MalteseCurrencyHandler(MalteseBaseHandler, BaseCurrencyHandler):
    """
    Normalizes currency formats like EUR 1.234,56, $500, 1.234,56 EUR.

    Uses 'u' to connect major and minor currency units.

    currencies.json format per entry:
      [major_sing, major_pl, minor_sing, minor_pl, gender_major, gender_minor]
    The first four indices match the common convention, so name selection
    comes straight from BaseCurrencyHandler (the trailing gender fields are
    unused, exactly as before the migration).

    Cents come from the first two decimal digits right-padded with zero
    ("€1,5" -> 50 ċenteżmi), per the common cents semantics.
    """

    conjunction = "u"

    # Superset of the common pattern: also accepts HRK, HUF, INR and Ft
    # suffix codes (kept from the pre-migration Maltese handler).
    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[\u00A0\s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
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
