from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import SpanishBaseHandler


class SpanishSignHandler(SpanishBaseHandler, BaseSignHandler):
    """
    Reads a leading minus sign as "menos":
    - "-5 °C"     -> "menos cinco grados Celsius"
    - "-2,5 km"   -> "menos dos coma cinco kilómetros"
    - "-50 EUR"   -> "menos cincuenta euros"

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "menos" is invariable and simply precedes the quantity, so the gender
    agreement of the number itself is unaffected (see
    SpanishBaseHandler._adjust_gender, which is driven by the following
    noun, not by the sign).

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100"), ISO dates ("2023-12-25") and hyphenated compounds
    ("teórico-práctico", "COVID-19") keep their dash (see BaseSignHandler).
    """

    minus_word = "menos"
