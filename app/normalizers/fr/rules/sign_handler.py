from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import FrenchBaseHandler


class FrenchSignHandler(FrenchBaseHandler, BaseSignHandler):
    """
    Speaks a leading minus sign as "moins":
    - "-5 °C"     -> "moins cinq degrés Celsius"
    - "-2,5 km"   -> "moins deux virgule cinq kilomètres"
    - "-50 €"     -> "moins cinquante euros"

    "moins" is invariable and simply precedes the quantity, so no gender
    agreement or elision applies (see FrenchBaseHandler._elide_de, which is
    for "de" only).

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100"), ISO dates ("2023-12-25") and hyphenated compounds
    ("arc-en-ciel", "Paris-Lyon") keep their dash (see BaseSignHandler).
    """

    minus_word = "moins"
