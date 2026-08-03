from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import GermanBaseHandler


class GermanSignHandler(GermanBaseHandler, BaseSignHandler):
    """
    Speaks a leading minus sign as "minus":
    - "-5 °C"    -> "minus fünf Grad Celsius"
    - "-2,5 km"  -> "minus zwei Komma fünf Kilometer"
    - "-50 EUR"  -> "minus fünfzig Euro"

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100"), ISO dates ("2023-12-25") and hyphenated compounds
    ("Deutsch-Englisch") keep their dash (see BaseSignHandler).
    """

    minus_word = "minus"
