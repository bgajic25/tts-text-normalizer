from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import GreekBaseHandler


class GreekRangeHandler(GreekBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "από ... έως ...":
    - "0-100 km/h"     -> "από 0 έως 100 km/h"
    - "από 0-100 km/h" -> "από 0 έως 100 km/h" (existing "από" kept)

    "μεταξύ" and "ανάμεσα" are the Greek "between"-class openers: they pair
    with "και", not with "έως" ("μεταξύ 10 και 20 τοις εκατό"), and must
    not pick up a second opener:
    - "Μεταξύ 10-20%"         -> "Μεταξύ 10 και 20%"
    - "ανάμεσα σε 10-20 λεπτά" -> "ανάμεσα σε 10 και 20 λεπτά"
    "ανάμεσα" is listed with its preposition, which is obligatory before
    the first bound; the bare word never touches a digit, so listing it
    alone would recognize nothing and "από" would be inserted after it.

    Known limitation: both openers govern the genitive, while the later
    handlers verbalize the bounds as nominative cardinals. Most bounds are
    indeclinable (δέκα, είκοσι, εκατό ...), so this only shows on 1/3/4 and
    the hundreds ("μεταξύ τρία και πέντε" for "μεταξύ τριών και πέντε") —
    the same gap "από ... έως ..." already has, and much smaller than the
    doubled opener it replaces.

    The numbers stay digits here; the measurement/number handlers verbalize
    them later, so units and gender agreement keep working. Scores ("3-1")
    and ISO dates ("2023-12-25") stay untouched (see BaseRangeHandler).
    """

    from_word = "από"
    to_word = "έως"
    from_word_alternatives = ("από",)
    #: Accented AND unaccented spellings: capitalized Greek drops the accent
    #: ("ΜΕΤΑΞΥ 10-20%"), and case-insensitive matching cannot fold "Υ" to
    #: "ύ", so the accentless form has to be listed as its own alternative.
    between_words = (
        "μεταξύ", "μεταξυ",
        "ανάμεσα σε", "αναμεσα σε",
        "ανάμεσα στα", "αναμεσα στα",
    )
    between_to_word = "και"
