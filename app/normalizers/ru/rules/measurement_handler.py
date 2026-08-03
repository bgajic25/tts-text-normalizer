import re

from app.normalizers.common.measurement_handler import BaseMeasurementHandler

from .base_handler import RussianBaseHandler

# Units with 3-form agreement: [nominative, genitive_singular, genitive_plural]
# The Cyrillic abbreviations repeat the forms of their Latin counterpart —
# "5 km" and "5 км" are the same unit and must be spoken identically.
_RU_UNIT_FORMS: dict[str, list[str]] = {
    "l":    ["литр",       "литра",       "литров"],
    "m":    ["метр",       "метра",       "метров"],
    "kg":   ["килограмм",  "килограмма",  "килограммов"],
    "mg":   ["миллиграмм", "миллиграмма", "миллиграммов"],
    "km":   ["километр",   "километра",   "километров"],
    "cm":   ["сантиметр",  "сантиметра",  "сантиметров"],
    "mm":   ["миллиметр",  "миллиметра",  "миллиметров"],
    "s":    ["секунда",    "секунды",     "секунд"],
    "ms":   ["миллисекунда", "миллисекунды", "миллисекунд"],
    "min":  ["минута",     "минуты",      "минут"],
    "sec":  ["секунда",    "секунды",     "секунд"],
    "h":    ["час",        "часа",        "часов"],
    "ml":   ["миллилитр",  "миллилитра",  "миллилитров"],
    "Nm":   ["ньютон-метр", "ньютон-метра", "ньютон-метров"],
    "V":    ["вольт",      "вольта",      "вольт"],
    "A":    ["ампер",      "ампера",      "ампер"],
    "л":    ["литр",       "литра",       "литров"],
    "м":    ["метр",       "метра",       "метров"],
    "кг":   ["килограмм",  "килограмма",  "килограммов"],
    "г":    ["грамм",      "грамма",      "граммов"],
    "мг":   ["миллиграмм", "миллиграмма", "миллиграммов"],
    "т":    ["тонна",      "тонны",       "тонн"],
    "км":   ["километр",   "километра",   "километров"],
    "см":   ["сантиметр",  "сантиметра",  "сантиметров"],
    "мм":   ["миллиметр",  "миллиметра",  "миллиметров"],
    "с":    ["секунда",    "секунды",     "секунд"],
    "сек":  ["секунда",    "секунды",     "секунд"],
    "мс":   ["миллисекунда", "миллисекунды", "миллисекунд"],
    "мин":  ["минута",     "минуты",      "минут"],
    "ч":    ["час",        "часа",        "часов"],
    "мл":   ["миллилитр",  "миллилитра",  "миллилитров"],
    "км/ч": ["километр в час", "километра в час", "километров в час"],
    "руб":  ["рубль",      "рубля",       "рублей"],
    "коп":  ["копейка",    "копейки",     "копеек"],
}

#: A unit key that is a SINGLE Cyrillic letter. Such a key is also an
#: ordinary Russian word or abbreviation, so it may only match attached to
#: the number — see ``_require_attached_cyrillic_letters``.
_SINGLE_CYRILLIC = re.compile(r"[\u0400-\u04FF]")

#: "1941г." is the year 1941 ("год"), not 1941 grams — the one collision
#: the attached-only rule cannot settle on its own, because "г" abbreviates
#: both "грамм" and "год". Numbers inside the year window
#: RussianYearHandler accepts (1000-2199) therefore keep their "г"; a
#: weight written attached inside that window ("1500г") is the accepted cost.
_YEAR_BEFORE_G = r"(?!(?:1\d{3}|2[01]\d{2})г)"


class RussianMeasurementHandler(RussianBaseHandler, BaseMeasurementHandler):
    """Normalizes measurement units into Russian spoken form.

    Adds 3-form numeral agreement for the units in ``_RU_UNIT_FORMS``: whole
    quantities pick the form via ``_ru_numeral_form`` and decimal quantities
    take the genitive singular ("2,6 секунды", "8,5 метра") — the case a
    decimal fraction governs. (The old default kept the genitive plural
    ("2,6 секунд"), which was ungrammatical AND unreachable by the feminine
    post-pass in the strategy.) Gender agreement itself (одна/две секунды)
    is applied on the final text by ``RussianNormalizerStrategy.normalize``,
    where it also covers nouns already written out in Cyrillic.
    """

    # Russian text is Cyrillic, so a stray LATIN letter next to a number
    # ("65 W", "2,6 s") is unambiguously a unit — spaced matching is safe.
    # Single CYRILLIC letters are the opposite case; see
    # ``_require_attached_cyrillic_letters``.
    allow_spaced_single_letter_units = True

    def __init__(self) -> None:
        super().__init__()
        for key, forms in _RU_UNIT_FORMS.items():
            info = self._units_map.get(key)
            if info is not None:
                info["forms"] = forms
        self._require_attached_cyrillic_letters()

    def _require_attached_cyrillic_letters(self) -> None:
        """Rebuilds ``pattern`` so a single-Cyrillic-letter unit matches only
        when it is ATTACHED to the number ("5с"), never spaced ("5 с ним").

        ``allow_spaced_single_letter_units`` is one flag per HANDLER, but
        Russian needs a per-SCRIPT answer: a stray Latin letter after a
        number cannot be a Russian word ("65 W"), while a stray Cyrillic one
        usually is — "5 с ним" is "5 with him", not "5 seconds him", and
        "1941 г." is the year 1941, not 1941 grams. Multi-letter
        abbreviations ("км", "мин", "руб") are unambiguous and stay spaced.

        Mirrors the alternation BaseMeasurementHandler.__init__ builds (same
        atomic number capture, same trailing boundary); only the
        spaced/attached split of the unit list and ``_YEAR_BEFORE_G`` differ.
        """
        attached = {u for u in self._units_map if _SINGLE_CYRILLIC.fullmatch(u)}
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
            rf"{self._number_guards()}\b{_YEAR_BEFORE_G}"
            rf"(?=(?P<number>{self._number_token()}))(?P=number)"
            rf"(?:{'|'.join(alternatives)})(?=\s|$|[^\w])"
        )

    def _select_unit_form(
        self, unit_info: dict, whole: int, decimal_digits: str
    ) -> str:
        forms: list[str] | None = unit_info.get("forms")
        if forms is None:
            return str(unit_info.get("text", ""))
        if decimal_digits:
            # A decimal fraction governs the genitive singular:
            # "2,6 секунды", "8,5 метра".
            return forms[1]
        return forms[self._ru_numeral_form(whole) - 1]
