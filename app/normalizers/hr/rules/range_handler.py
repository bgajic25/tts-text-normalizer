from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import CroatianBaseHandler


class CroatianRangeHandler(CroatianBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "od ... do ...":
    - "0-100 km/h"        -> "od 0 do 100 km/h"
    - "od 0-100 km/h"     -> "od 0 do 100 km/h" (existing "od" kept)
    - "između 10-20%"     -> "između 10 i 20%" ("između" takes "i", not
      a second "od ... do": "između od 10 do 20" is ungrammatical)

    The numbers stay digits here; the measurement/year/number handlers
    verbalize them later. Scores ("3-1") and ISO dates ("2023-12-25")
    stay untouched (see BaseRangeHandler).
    """

    from_word = "od"
    to_word = "do"
    #: "između" governs the genitive, which the hook cannot express — but
    #: the numerals a range holds are read in their base form anyway
    #: ("između deset i dvadeset posto"), so the emitted shape is the one
    #: a Croatian speaker reads aloud.
    between_words = ("između",)
    between_to_word = "i"
