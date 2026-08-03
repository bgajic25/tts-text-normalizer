"""Shared measurement handler (5 km, 3.50 km, 25°C, 50%)."""
import re
from typing import Any

from .base_handler import LanguageBaseHandler, safe_replacement


class BaseMeasurementHandler(LanguageBaseHandler):
    """
    Normalizes "<number> <unit>" expressions using ``data/measurements.json``.

    Supports BOTH unit-value shapes found across the languages:
    - plain string (en/sr style):    "km": "kilometers"
    - dict (fr/es/ru style):         "km": {"text": "kilomètres",
                                            "singular": "kilomètre",
                                            "gender": "m", ...}
    Plain strings are normalized internally to ``{"text": value}``; extra
    dict keys (e.g. "gender") are preserved for language hooks.

    The number goes through ``_parse_amount`` and decimals are read
    digit-by-digit, exactly like ``BaseNumberHandler``:
    "3.50 km" -> "three point five zero kilometers".

    Hooks for subclasses:
    - ``_format_number(whole, decimal_digits, unit_info)``: how the numeric
      part is spoken (override e.g. for gender agreement — French).
    - ``_select_unit_form(unit_info, whole, decimal_digits)``: which unit
      form to use; defaults to "singular" key for exactly 1, else "text".
    - ``_singularize(text)``: heuristic fallback when the data has no
      "singular" key (English overrides this with -s stripping).
    """

    measurements_file: str = "measurements.json"

    #: Single-letter ALPHABETIC units ("m", "l", "s", "W") are prone to false
    #: positives when separated from the number (Serbian "5 s njim" = "with
    #: him", not seconds), so by default they only match ATTACHED to the
    #: number ("38m", "2,0l"). Languages whose script makes a stray Latin
    #: letter unambiguous (Cyrillic Russian) may opt back in to spaced
    #: matching. Symbols ("%", "\u00B0") are not affected.
    allow_spaced_single_letter_units: bool = False

    def __init__(self) -> None:
        data = self._load_json_data(self.measurements_file)
        raw_units = data.get("units", {}) if isinstance(data, dict) else {}

        self._units_map: dict[str, dict[str, Any]] = {}
        for key, val in raw_units.items():
            self._units_map[key] = val if isinstance(val, dict) else {"text": val}

        if self._units_map:
            def is_risky(unit: str) -> bool:
                return (
                    len(unit) == 1
                    and unit.isalpha()
                    and not self.allow_spaced_single_letter_units
                )

            sorted_units = sorted(self._units_map.keys(), key=len, reverse=True)
            spaced = [u for u in sorted_units if not is_risky(u)]
            attached_only = [u for u in sorted_units if is_risky(u)]

            alternatives = []
            if spaced:
                spaced_pattern = "|".join(re.escape(u) for u in spaced)
                alternatives.append(rf"[\u00A0\s]*(?P<unit>{spaced_pattern})")
            if attached_only:
                attached_pattern = "|".join(re.escape(u) for u in attached_only)
                alternatives.append(rf"(?P<unit_attached>{attached_pattern})")

            # The number is matched ATOMICALLY (lookahead capture + immediate
            # backreference): once captured it can never be re-split by
            # backtracking. This prevents two real bugs:
            # - quadratic-backtracking DoS on long digit/separator runs
            #   ("5,5,5,...") — every failed unit match used to retry the
            #   number at each separator split;
            # - digit-leading units stealing digits — "24K" used to match as
            #   number "2" + unit "4K" ("24K gold" -> "two 4K gold").
            self.pattern = re.compile(
                rf"{self._number_guards()}"
                rf"\b(?=(?P<number>{self._number_token()}))(?P=number)"
                rf"(?:{'|'.join(alternatives)})(?=\s|$|[^\w])"
            )
        # else: keep the never-matching default pattern (no-op handler).

    @safe_replacement
    def _replace(self, number: str, unit: str, unit_attached: str = "") -> str:
        unit = unit or unit_attached
        unit_info = self._units_map.get(unit)
        if unit_info is None:
            raise ValueError(f"Unsupported measurement unit: {unit}")

        if not number:
            # JSON boundary: values are untyped, str() pins the return type.
            return str(unit_info["text"])

        whole_val, decimal_digits = self._parse_amount(number)
        number_text = self._format_number(whole_val, decimal_digits, unit_info)
        unit_text = self._select_unit_form(unit_info, whole_val, decimal_digits)
        return f"{number_text} {unit_text}"

    # --- Hooks -----------------------------------------------------------

    def _format_number(
        self, whole: int, decimal_digits: str, unit_info: dict[str, Any]
    ) -> str:
        return self._format_decimal(whole, decimal_digits)

    def _select_unit_form(
        self, unit_info: dict[str, Any], whole: int, decimal_digits: str
    ) -> str:
        text = str(unit_info.get("text", ""))
        if whole == 1 and not decimal_digits:
            singular = unit_info.get("singular")
            if singular:
                return str(singular)
            return self._singularize(text)
        return text

    def _singularize(self, unit_text: str) -> str:
        """Fallback when the unit data has no explicit "singular" form.

        The base implementation returns the text unchanged; languages with
        regular plural morphology (e.g. English) override this."""
        return unit_text
