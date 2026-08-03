from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import ItalianBaseHandler


class ItalianSignHandler(ItalianBaseHandler, BaseSignHandler):
    """
    Reads a leading minus sign as "meno":
    - "-5 °C"     -> "meno cinque gradi Celsius"
    - "-2,5 km"   -> "meno due virgola cinque chilometri"
    - "-50 EUR"   -> "meno cinquanta euro"

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100"), ISO dates ("2023-12-25") and hyphenated compounds
    ("greco-romano") keep their dash (see BaseSignHandler).
    """

    minus_word = "meno"
