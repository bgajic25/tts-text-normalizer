from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import MalteseBaseHandler


class MalteseSignHandler(MalteseBaseHandler, BaseSignHandler):
    """
    Reads a leading minus sign as "minus":
    - "-5 °C"    -> "minus ħamsa gradi Celsius"
    - "-2,5 km"  -> "minus tnejn virgola ħamsa kilometri"
    - "-50 EUR"  -> "minus ħamsin ewro"

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "minus" is the everyday Maltese reading of the sign (the same word the
    custom cardinal converter uses for negative ints) and it is
    indeclinable, so the quantity behind it keeps the counted-noun form it
    would have on its own ("minus mitt kilometru").

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100"), ISO dates ("2023-12-25") and hyphenated compounds
    ("Il-Ford", "COVID-19") keep their dash (see BaseSignHandler).
    """

    minus_word = "minus"
