from app.normalizers.common.sign_handler import BaseSignHandler

from .base_handler import NepaliBaseHandler


class NepaliSignHandler(NepaliBaseHandler, BaseSignHandler):
    """
    Reads a leading minus sign as "माइनस":
    - "-5 °C"    -> "माइनस पाँच डिग्री सेल्सियस"
    - "-2,5 km"  -> "माइनस दुई दशमलव पाँच किलोमिटर"
    - "-50 NPR"  -> "माइनस पचास रुपैयाँ"

    Without it TTSCleanupHandler deletes the dash and the quantity is read
    as its positive counterpart — a meaning inversion in exactly the
    domains this normalizer serves (weather, finance).

    "माइनस", not "ऋण": Nepali has both, and they belong to different
    registers. "ऋण" (ṛṇa) is the Sanskritic mathematical term — it is the
    word of the school textbook ("ऋणात्मक संख्या" = negative number) and,
    standing alone, its everyday meaning is "debt/loan", so "ऋण पाँच
    डिग्री" invites a listener to hear a noun ("debt") before the number.
    "माइनस" is the borrowed word actually spoken for the SIGN of a
    quantity in Nepali weather and financial reporting ("माइनस ५०
    डिग्री सेल्सियस") — which is precisely the material a TTS pipeline
    reads aloud. ``_nepali_cardinal`` in this package already renders a
    negative integer with "माइनस", so this also keeps a single spelling
    for the sign no matter which path produced it.

    "माइनस" is invariable and simply precedes the quantity, so the
    following number and unit keep the plain cardinal form the
    measurement/currency handlers already produce.

    Devanagari digits work here for free: ``\\d`` and ``\\w`` match the
    Unicode Nd class, so "-५ °C" is signed and "३-१" is still protected
    as a score.

    The number stays digits here; the currency/measurement/number handlers
    verbalize it later. Scores ("3-1"), subtraction ("5 - 3"), ranges
    ("0-100"), ISO dates ("2023-12-25") and hyphenated compounds
    ("ई-मेल", "COVID-19") keep their dash (see BaseSignHandler).

    KNOWN GAP (shared pattern, not fixable here): a prefix currency symbol
    between the sign and the digits — "-€50" — is not matched, because
    ``BaseSignHandler`` requires a digit right after the sign. A suffix
    marker ("-50 EUR", "-50 €") is signed correctly.
    """

    minus_word = "माइनस"
