import re

from app.normalizers.common.currency_handler import BaseCurrencyHandler

from .base_handler import EnglishBaseHandler


class EnglishCurrencyHandler(EnglishBaseHandler, BaseCurrencyHandler):
    """Normalizes currency formats like €1,234.56, $11,230.00, 1,234.56€, or 500 USD."""

    conjunction = "and"

    #: "$1.5 million" -> "one point five million dollars".
    scale_words = ("million", "billion", "trillion")

    # Extended over the common default with the INR/CAD/AUD suffix codes,
    # all of which the English currency data supports.
    pattern = re.compile(
        r"(?P<prefix_symbol>€|\$|£|¥|₹|₿)[ \s]*"
        r"(?P<prefix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)\b"
        r"|"
        r"(?<!\d)(?<!\d[.,])"
        r"(?P<suffix_amount>\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
        r"[ \s]*"
        r"(?P<suffix_code>RSD\b|USD\b|EUR\b|GBP\b|JPY\b|CHF\b|INR\b|CAD\b|AUD\b"
        r"|BTC\b|[€$£¥₹₿])"
    )
