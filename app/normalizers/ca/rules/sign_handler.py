from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import CatalanBaseHandler


class CatalanSignHandler(CatalanBaseHandler, BaseSignHandler):
    """
    Reads a leading minus sign as "menys":
    - "-5 °C"     -> "menys cinc graus Celsius"
    - "-2,5 km"   -> "menys dos coma cinc quilòmetres"
    - "-50 EUR"   -> "menys cinquanta euros"

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "menys" is invariable and simply precedes the quantity, so the gender
    agreement of the number itself is unaffected (see
    CatalanBaseHandler._adjust_gender, which is driven by the following
    unit, not by the sign).

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100"), ISO dates ("2023-12-25") and hyphenated compounds
    ("teòrico-pràctic", "COVID-19") keep their dash (see BaseSignHandler).
    """

    minus_word = "menys"
