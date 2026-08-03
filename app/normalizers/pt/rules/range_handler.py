from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import PortugueseBaseHandler


class PortugueseRangeHandler(PortugueseBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "de ... a ...":
    - "0-100 km/h"          -> "de 0 a 100 km/h"
    - "de 0-100 km/h"       -> "de 0 a 100 km/h" (existing "de" kept)
    - "entre 10-20%"        -> "entre 10 e 20%"
    - "entre os 10-20 anos" -> "entre os 10 e 20 anos"

    "entre" is the Portuguese "between"-class opener and pairs with "e",
    not with "de ... a ...", so it switches the joining word instead of
    getting a second opener ("entre de 10 a 20" is not Portuguese). The
    article forms "entre os"/"entre as" are listed too, because the article
    sits between the opener and the digits ("entre os 10-20 anos"); they are
    ordered before bare "entre" so the longest opener wins.

    The numbers stay digits here; the measurement/number handlers verbalize
    them later. Scores ("3-1") and ISO dates ("2023-12-25") stay untouched
    (see BaseRangeHandler).
    """

    from_word = "de"
    to_word = "a"
    from_word_alternatives = ("de",)
    between_words = ("entre os", "entre as", "entre")
    between_to_word = "e"
