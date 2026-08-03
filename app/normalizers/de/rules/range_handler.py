from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import GermanBaseHandler


class GermanRangeHandler(GermanBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "von ... bis ...":
    - "0-100 km/h"     -> "von 0 bis 100 km/h"
    - "von 0-100 km/h" -> "von 0 bis 100 km/h" (existing "von" kept)

    "zwischen" is a "between"-class opener: German pairs it with "und",
    not with "bis" ("zwischen 10 und 20 Prozent"), and it must not pick up
    a second opener:
    - "zwischen 10-20%" -> "zwischen 10 und 20%"

    The numbers stay digits here; the measurement/number handlers verbalize
    them later. Scores ("3-1") and ISO dates ("2023-12-25") stay untouched
    (see BaseRangeHandler).
    """

    from_word = "von"
    to_word = "bis"
    between_words = ("zwischen",)
    between_to_word = "und"
