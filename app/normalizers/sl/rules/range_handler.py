from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import SlovenianBaseHandler


class SlovenianRangeHandler(SlovenianBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "od ... do ...":
    - "0-100 km/h"    -> "od 0 do 100 km/h"
    - "od 0-100 km/h" -> "od 0 do 100 km/h" (existing "od" kept)
    - "med 10-20 %"   -> "med 10 in 20 %" (existing "med" takes "in",
      not a second "od ... do": "med od 10 do 20" is not Slovenian)

    The numbers stay digits here; the measurement/year/number handlers
    verbalize them later. Scores ("3-1") and ISO dates ("2023-12-25")
    stay untouched (see BaseRangeHandler).

    KNOWN GAP: "med" governs the INSTRUMENTAL, so the fully standard
    reading is "med desetimi in dvajsetimi odstotki". The numerals are
    verbalized downstream in the nominative, and this hook can only choose
    the joining word, so the output is "med deset in dvajset odstotkov".
    That is the ordinary uninflected-numeral reading and is far closer than
    the doubled opener it replaces; inflecting it would require verbalizing
    the bounds here, which would strand the unit ("%", "km/h") for the
    measurement handler.
    """

    from_word = "od"
    to_word = "do"
    #: Slovenian "between" is "med X in Y" — a different joining word than
    #: the "od X do Y" of a bare range.
    between_words = ("med",)
    between_to_word = "in"
