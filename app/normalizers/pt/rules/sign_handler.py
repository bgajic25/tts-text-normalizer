from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import PortugueseBaseHandler


class PortugueseSignHandler(PortugueseBaseHandler, BaseSignHandler):
    """
    Reads a leading minus sign as "menos":
    - "-5 °C"     -> "menos cinco graus Celsius"
    - "-2,5 km"   -> "menos dois vírgula cinco quilómetros"
    - "-50 EUR"   -> "menos cinquenta euros"

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "menos" is invariable and merely precedes the quantity, so it does not
    disturb the gender agreement of the numeral itself (see
    PortugueseBaseHandler._adjust_gender, which is driven by the following
    unit, not by the sign).

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100"), ISO dates ("2023-12-25") and hyphenated compounds
    ("luso-brasileiro", "COVID-19") keep their dash (see BaseSignHandler).
    """

    minus_word = "menos"
