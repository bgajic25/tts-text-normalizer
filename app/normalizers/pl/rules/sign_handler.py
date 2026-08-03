from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import PolishBaseHandler


class PolishSignHandler(PolishBaseHandler, BaseSignHandler):
    """
    Speaks a leading minus sign: "-5 °C" -> "minus pięć stopni Celsjusza".

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "minus" is the everyday Polish reading of the sign and it is
    indeclinable, so the quantity behind it keeps the form it would have
    on its own ("minus dwa przecinek pięć kilometrów"): no case or gender
    agreement is needed here.

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100"), ISO dates ("2023-12-25") and hyphenated compounds
    ("czarno-biały", "COVID-19") keep their dash (see BaseSignHandler).
    """

    minus_word = "minus"
