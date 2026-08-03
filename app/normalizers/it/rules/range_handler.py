from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import ItalianBaseHandler


class ItalianRangeHandler(ItalianBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "da ... a ...":
    - "0-100 km/h"    -> "da 0 a 100 km/h"
    - "da 0-100 km/h" -> "da 0 a 100 km/h" (existing "da" kept)

    "tra" and "fra" are "between"-class openers: Italian pairs them with
    "e", not with "a" ("tra 10 e 20 gradi"), and they must not pick up a
    second opener. Both forms are listed because they are free variants —
    the choice is euphonic ("fra i treni", "tra fratelli"), so a writer may
    use either:
    - "tra 10-20%"        -> "tra 10 e 20%"
    - "fra 2-3 settimane" -> "fra 2 e 3 settimane"

    The numbers stay digits here; the measurement/number handlers verbalize
    them later. Scores ("3-1") and ISO dates ("2023-12-25") stay untouched
    (see BaseRangeHandler).
    """

    from_word = "da"
    to_word = "a"
    from_word_alternatives = ("da",)
    between_words = ("tra", "fra")
    between_to_word = "e"
