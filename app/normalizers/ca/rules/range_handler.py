from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import CatalanBaseHandler


class CatalanRangeHandler(CatalanBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "de ... a ...":
    - "0-100 km/h"    -> "de 0 a 100 km/h"
    - "de 0-100 km/h" -> "de 0 a 100 km/h" (existing "de" kept)
    - "entre 10-20%"  -> "entre 10 i 20%" (an "entre" opener pairs with
      "i", never with "a": "entre deu i vint per cent")

    The numbers stay digits here; the measurement/number handlers verbalize
    them later. Scores ("3-1") and ISO dates ("2023-12-25") stay untouched
    (see BaseRangeHandler).
    """

    from_word = "de"
    to_word = "a"
    from_word_alternatives = ("de",)
    between_words = ("entre",)
    between_to_word = "i"
