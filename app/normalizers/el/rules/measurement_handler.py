import re

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import GreekBaseHandler

#: A unit key that is a SINGLE GREEK letter. Such a key is also an ordinary
#: Greek word or the head of an everyday abbreviation, so it may only match
#: ATTACHED to the number — see ``_require_attached_greek_letters``.
_SINGLE_GREEK = re.compile(r"[\u0370-\u03FF\u1F00-\u1FFF]")


class GreekMeasurementHandler(GreekBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Greek spoken form.

    The whole part of the number agrees in gender with the unit
    (``"gender"`` key in measurements.json): "25°C" ->
    "είκοσι πέντε βαθμοί Κελσίου" (masculine). Decimal digits are read
    individually and stay neuter: "3,5 km" -> "τρία κόμμα πέντε χιλιόμετρα".

    Single-letter units need a per-SCRIPT answer, so this handler opts into
    spaced matching and then narrows it (see
    ``_require_attached_greek_letters``): a bare LATIN letter beside a
    number inside Greek-script text is unambiguously a unit ("38 m",
    "2 l"), while a bare GREEK one is far more often the head of an
    abbreviation than a unit — "476 μ.Χ." (AD) would read as
    "476 μέτρα Χ", "5 κ.λπ." ("and so on") as "5 κιλά", "10 κ.ά." as
    "10 κιλά". The native abbreviations "μ"/"λ"/"κ" therefore keep matching
    only when attached ("38μ", "2λ"), the shape in which they really are
    units.
    """

    allow_spaced_single_letter_units = True

    def __init__(self) -> None:
        super().__init__()
        self._require_attached_greek_letters()

    def _require_attached_greek_letters(self) -> None:
        """Rebuilds ``pattern`` so a single-GREEK-letter unit matches only
        when it is ATTACHED to the number ("38μ"), never spaced ("38 μ.Χ.").

        ``allow_spaced_single_letter_units`` is one flag per HANDLER, but
        Greek needs one answer per script: flipping it off to protect the
        native abbreviations silently dropped the spaced LATIN units that
        used to work ("38 m", "2 l"), while leaving it on reintroduces the
        false positives above. Multi-letter abbreviations ("χλμ", "κ.εκ")
        are unambiguous and stay spaced.

        Mirrors the alternation BaseMeasurementHandler.__init__ builds (same
        atomic number capture, same trailing boundary); only the
        spaced/attached split of the unit list differs.
        """
        attached = {u for u in self._units_map if _SINGLE_GREEK.fullmatch(u)}
        if not attached:
            return
        by_length = sorted(self._units_map, key=len, reverse=True)
        spaced_pattern = "|".join(
            re.escape(u) for u in by_length if u not in attached
        )
        attached_pattern = "|".join(
            re.escape(u) for u in by_length if u in attached
        )
        alternatives = []
        if spaced_pattern:
            alternatives.append(rf"[\u00A0\s]*(?P<unit>{spaced_pattern})")
        alternatives.append(rf"(?P<unit_attached>{attached_pattern})")
        self.pattern = re.compile(
            rf"{self._number_guards()}\b"
            rf"(?=(?P<number>{self._number_token()}))(?P=number)"
            rf"(?:{'|'.join(alternatives)})(?=\s|$|[^\w])"
        )

    def _format_number(self, whole: int, decimal_digits: str, unit_info: dict) -> str:
        whole_text = self._to_cardinal(whole, unit_info.get("gender", "n"))
        if not decimal_digits:
            return whole_text
        return f"{whole_text} {self.decimal_word} {self._spell_digits(decimal_digits)}"
