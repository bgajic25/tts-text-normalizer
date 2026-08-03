from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import SerbianBaseHandler


class SerbianRangeHandler(SerbianBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges with "od ... do ...":
    - "0-100 km/h"     -> "od 0 do 100 km/h"
    - "od 0-100 km/h"  -> "od 0 do 100 km/h" (existing "od" kept)
    - "između 10-20%"  -> "između 10 i 20%" ("između" pairs with "i";
      "između od 10 do 20" is ungrammatical)

    The numbers stay digits here; the measurement/year/number handlers
    verbalize them later. Scores ("3-1") and ISO dates ("2023-12-25")
    stay untouched (see BaseRangeHandler).
    """

    from_word = "od"
    to_word = "do"
    #: Serbian is digraphic, so an opener ALREADY IN THE TEXT is recognized
    #: in both scripts — otherwise the Cyrillic spelling got a second,
    #: Latin opener ("од 0-100" -> "од od nula do sto"). Inserted words stay
    #: Latin, which is the script this package emits everywhere (dictionary,
    #: months, currencies): "од 0-100 km/h" -> "од nula do sto ...".
    from_word_alternatives = ("od", "од")
    #: "između" governs the genitive, which this hook cannot express — but
    #: the numerals inside a range are read in their base form anyway
    #: ("između deset i dvadeset posto", "između dva i tri sata"), so what
    #: is emitted is what a Serbian speaker says. "izmedju" is the
    #: ASCII-digraph spelling ("dj" for "đ"), common in Serbian input and
    #: already present in this corpus ("Rodjen ...").
    between_words = ("između", "izmedju", "између")
    between_to_word = "i"
