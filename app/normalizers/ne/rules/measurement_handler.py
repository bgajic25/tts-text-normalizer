from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import NepaliBaseHandler


class NepaliMeasurementHandler(NepaliBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Nepali spoken form.

    measurements.json stores plain-string unit names (Nepali measure nouns
    do not inflect for number), so the base handler's string/dict support
    covers everything. Decimal digits are read individually:
    "3.5 km" -> "तीन दशमलव पाँच किलोमिटर".

    Nepali text is written in Devanagari, so a bare Latin letter next to a
    number (e.g. "38 m") is never confusable with a Nepali word the way it
    can be in Latin-script languages (Serbian "5 s njim" = "with him") —
    same reasoning as Russian's Cyrillic script. Single-letter units are
    therefore allowed to match spaced from the number, not just attached.
    """

    allow_spaced_single_letter_units = True
