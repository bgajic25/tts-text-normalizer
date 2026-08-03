from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import GreekBaseHandler


class GreekSignHandler(GreekBaseHandler, BaseSignHandler):
    """
    Reads a leading minus sign as "μείον":
    - "-5 °C"     -> "μείον πέντε βαθμοί Κελσίου"
    - "-2,5 km"   -> "μείον δύο κόμμα πέντε χιλιόμετρα"
    - "-50 EUR"   -> "μείον πενήντα ευρώ"

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "μείον", not "πλην": Greek has two words for the minus sign and they are
    not interchangeable. "πλην" is the arithmetic operator read in an
    equation ("πέντε πλην τρία") and otherwise a preposition meaning
    "except"; "μείον" is the sign of a negative QUANTITY and the only form
    used in weather and financial speech ("μείον πέντε βαθμοί", "μείον δύο
    τοις εκατό"). This handler only ever fires on a signed quantity —
    subtraction keeps its dash — so "μείον" is the correct reading, and it
    matches ``_greek_cardinal``, which already renders negative integers
    with "μείον".

    "μείον" is invariable and simply precedes the quantity, so the gender
    agreement of the number itself is unaffected (the measurement/currency
    handlers keep driving it from the following unit noun).

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100"), ISO dates ("2023-12-25") and hyphenated compounds
    ("ελληνο-ρωμαϊκός", "COVID-19") keep their dash (see BaseSignHandler).
    """

    minus_word = "μείον"
