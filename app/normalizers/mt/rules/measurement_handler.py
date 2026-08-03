from typing import Any

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import MalteseBaseHandler, safe_replacement


class MalteseMeasurementHandler(MalteseBaseHandler, BaseMeasurementHandler):
    """
    Normalizes measurement units into Maltese spoken form.
    Uses 'virgola' as the spoken decimal separator; decimal digits are
    read individually.

    Counted-noun grammar for the exact amounts 1 and 100:
    - 1 puts wieħed/waħda AFTER the singular noun, agreeing in gender
      ("1 km" -> "kilometru wieħed", "1 sec" -> "sekonda waħda"); units
      whose complement follows the head noun carry an explicit "one" form
      in measurements.json ("1 km/h" -> "kilometru wieħed fis-siegħa");
    - 100 is the construct "mitt" + SINGULAR noun ("100 km" ->
      "mitt kilometru", never "mija kilometri").

    NOTE (documented current behavior): other counted amounts keep the
    plain cardinal + plural form ("5 km" -> "ħamsa kilometri"), not the
    idiomatic Maltese counted form ("ħames kilometri").

    Examples:
    - 7,5 km  -> sebgħa virgola ħamsa kilometri
    - 25°C    -> ħamsa u għoxrin gradi Celsius
    - 1 km    -> kilometru wieħed
    - 100 km  -> mitt kilometru
    """

    #: Units read as a phrase, not a counted noun — "fil-mija" is "in the
    #: hundred" and CO2 is a substance name — so 1 and 100 keep the plain
    #: cardinal ("wieħed fil-mija", "mija fil-mija", never "mitt fil-mija").
    _uncounted_units = frozenset({"%", "CO2"})

    @safe_replacement
    def _replace(self, number: str, unit: str, unit_attached: str = "") -> str:
        unit_key = unit or unit_attached
        unit_info = self._units_map.get(unit_key)
        if unit_info is None:
            raise ValueError(f"Unsupported measurement unit: {unit_key}")

        if not number:
            # JSON boundary: values are untyped, str() pins the return type.
            return str(unit_info["text"])

        whole, decimal_digits = self._parse_amount(number)
        if not decimal_digits and unit_key not in self._uncounted_units:
            if whole == 1:
                return self._one_with_unit(unit_info)
            if whole == 100:
                return f"mitt {self._singular_form(unit_info)}"

        number_text = self._format_number(whole, decimal_digits, unit_info)
        unit_text = self._select_unit_form(unit_info, whole, decimal_digits)
        return f"{number_text} {unit_text}"

    def _singular_form(self, unit_info: dict[str, Any]) -> str:
        return str(unit_info.get("singular") or unit_info["text"])

    def _one_with_unit(self, unit_info: dict[str, Any]) -> str:
        """"1 <unit>" with the numeral AFTER the noun ("kilometru wieħed").

        An explicit "one" entry wins — needed when a complement follows the
        head noun ("kilometru wieħed fis-siegħa", "dawra waħda fil-minuta");
        otherwise wieħed/waħda is postposed to the singular form, agreeing
        with the unit's gender."""
        one = unit_info.get("one")
        if one:
            return str(one)
        numeral = "waħda" if unit_info.get("gender") == "f" else "wieħed"
        return f"{self._singular_form(unit_info)} {numeral}"
