from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import RussianBaseHandler


class RussianSignHandler(RussianBaseHandler, BaseSignHandler):
    """
    Speaks a leading minus sign as "минус":
    - "-5 °C"    -> "минус пять градусов Цельсия"
    - "-2,5 km"  -> "минус два запятая пять километра"
    - "-100"     -> "минус сто"

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "минус" is indeclinable and does not govern a case of its own, so the
    quantity behind it keeps the form it would have on its own ("минус два
    запятая пять километра"): no agreement work is needed here.

    Scores ("3-1"), subtraction ("5 - 3"), ranges ("0-100"), ISO dates
    ("2023-12-25") and hyphenated compounds ("Санкт-Петербург",
    "COVID-19") keep their dash (see BaseSignHandler).
    """

    minus_word = "минус"
