from app.normalizers.common.range_handler import BaseRangeHandler

from .base_handler import EnglishBaseHandler


class EnglishRangeHandler(EnglishBaseHandler, BaseRangeHandler):
    """
    Reads ascending numeric ranges as "from N to M" before the dash cleanup
    can split them: "0-100 km/h" -> "from 0 to 100 km/h" (later handlers
    then verbalize the numbers and the unit).

    "between" is the one English opener that takes "and" rather than "to",
    so a range that already starts with it keeps its own grammar:
    "between 10-20%" -> "between 10 and 20%", never "between from 10 to 20%".
    """

    from_word = "from"
    to_word = "to"
    between_words = ("between",)
    between_to_word = "and"
