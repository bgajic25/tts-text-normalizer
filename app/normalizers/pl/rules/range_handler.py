from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import PolishBaseHandler


class PolishRangeHandler(PolishBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "od ... do ...":
    - "0-100 km/h"    -> "od 0 do 100 km/h"
    - "od 0-100 km/h" -> "od 0 do 100 km/h" (existing "od" kept)

    "Między"/"pomiędzy" is the Polish "between"-class opener and takes a
    DIFFERENT joining word — "między X a Y", never "między od X do Y":
    - "między 10-20%" -> "między 10 a 20%" (not "między od 10 do 20%")
    "a" (not "i") is the normative joiner when the two bounds delimit one
    span, which is exactly what a numeric range is.

    The numbers stay digits here; the measurement/year/number handlers
    verbalize them later. Scores ("3-1") and ISO dates ("2023-12-25")
    stay untouched (see BaseRangeHandler).

    Known limitation (tracked as 23-range-dash in the grammar backlog):
    the later handlers verbalize the bounds as nominative cardinals
    ("od zero do sto", "między dziesięć a dwadzieścia"), while "od"/"do"
    govern the genitive ("od zera do stu") and "między" the instrumental
    ("między dziesięcioma a dwudziestoma").
    Fixing that needs case-inflected cardinal converters. The word-level
    hook cannot express it, but the opener/joiner it CAN express is worth
    setting: the structure is right and only the case endings are off,
    versus the doubled-opener nonsense ("między od dziesięć do
    dwadzieścia") that leaving it unset produces.
    """

    from_word = "od"
    to_word = "do"
    between_words = ("między", "pomiędzy")
    between_to_word = "a"
