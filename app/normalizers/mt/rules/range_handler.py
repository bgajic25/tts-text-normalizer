from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import MalteseBaseHandler


class MalteseRangeHandler(MalteseBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "minn ... sa ...":
    - "0-100 km/h"      -> "minn 0 sa 100 km/h"
    - "minn 0-100 km/h" -> "minn 0 sa 100 km/h" (existing "minn" kept)
    - "bejn 10-20%"     -> "bejn 10 u 20%" ("bejn X u Y", never
      "bejn minn X sa Y")

    "bejn" is the Maltese "between"-class opener and takes the plain
    conjunction "u" ("and"), not "sa". Maltese "u" is invariant — it
    needs no case, article or vowel-sandhi change — so the shared hook
    expresses the construction exactly. It does collide with the "u"
    inside compound numerals ("bejn wieħed u għoxrin u tletin" for
    "bejn 21-30"), but that ambiguity is the spoken language's own: a
    Maltese speaker reads it that way too.

    The numbers stay digits here; the measurement/number handlers
    verbalize them later. Scores ("3-1") and ISO dates ("2023-12-25")
    stay untouched (see BaseRangeHandler).
    """

    from_word = "minn"
    to_word = "sa"
    from_word_alternatives = ("minn",)
    between_words = ("bejn",)
    between_to_word = "u"
