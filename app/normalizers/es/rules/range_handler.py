from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import SpanishBaseHandler


class SpanishRangeHandler(SpanishBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "de ... a ...":
    - "0-100 km/h"       -> "de 0 a 100 km/h"
    - "de 0-100 km/h"    -> "de 0 a 100 km/h" (existing "de" kept)
    - "desde 0-100 km/h" -> "desde 0 a 100 km/h" ("desde ... a ..." is the
      long form of the same opener, so it is recognized too and never
      collects a second "de")

    "entre" is the Spanish "between"-class opener: it pairs with "y", not
    with "a" ("entre 10 y 20 por ciento"), and it must not pick up a second
    opener:
    - "entre 10-20%" -> "entre 10 y 20%"

    "y" is safe to insert unconditionally even though Spanish turns it into
    "e" before an [i] sound: no Spanish numeral word begins with one
    ("uno" ... "once", "cien", "mil", "millón"), so the upper bound can
    never trigger the change.

    The numbers stay digits here; the measurement/number handlers verbalize
    them later. Scores ("3-1") and ISO dates ("2023-12-25") stay untouched
    (see BaseRangeHandler).
    """

    from_word = "de"
    to_word = "a"
    from_word_alternatives = ("de", "desde")
    between_words = ("entre",)
    between_to_word = "y"
