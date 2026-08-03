from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import HungarianBaseHandler


class HungarianSignHandler(HungarianBaseHandler, BaseSignHandler):
    """
    Speaks a leading minus sign as "mínusz":
    - "-5 °C"     -> "mínusz öt Celsius fok"
    - "-2,5 km"   -> "mínusz kettő egész öt kilométer"
    - "-1500 Ft"  -> "mínusz ezerötszáz forint"

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "mínusz" is an invariable particle in front of the quantity and takes
    no case suffix of its own, so the number behind it keeps the form it
    would have alone, including a case suffix that belongs to the noun
    phrase ("-5 °C-tól" -> "mínusz öt Celsius foktól").

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100" — already consumed by HungarianRangeHandler), ISO dates
    ("2023-12-25") and hyphenated compounds ("fekete-fehér", "COVID-19")
    keep their dash (see BaseSignHandler).
    """

    minus_word = "mínusz"
