from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import FrenchBaseHandler


class FrenchRangeHandler(FrenchBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "de ... à ...":
    - "0-100 km/h"    -> "de 0 à 100 km/h"
    - "de 0-100 km/h" -> "de 0 à 100 km/h" (existing "de" kept)

    "entre" is the French "between"-class opener: it pairs with "et", not
    with "à" ("entre 10 et 20 pour cent"), and must not collect a second
    opener:
    - "entre 10-20%" -> "entre 10 et 20%"

    The numbers stay digits here; the measurement/number handlers verbalize
    them later. "de" is inserted unelided on purpose: the numbers it
    precedes may verbalize to non-eliding words ("de huit", "de onze" —
    see FrenchBaseHandler._NON_ELIDING_WORDS). Scores ("3-1") and ISO
    dates ("2023-12-25") stay untouched (see BaseRangeHandler).
    """

    from_word = "de"
    to_word = "à"
    from_word_alternatives = ("de",)
    between_words = ("entre",)
    between_to_word = "et"
