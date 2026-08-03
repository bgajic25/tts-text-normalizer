"""Nepali base handler — thin subclass of the shared common core.

num2words has NO Nepali support, so this module keeps the custom converter
(``_nepali_cardinal``: irregular 0-99 lookup table plus South Asian
crore/lakh grouping) and overrides ``_to_cardinal`` so every shared helper
(``_format_decimal``, ``_spell_digits``, the common number/measurement/
currency handlers) routes through it.

``safe_replacement`` is re-exported so existing imports keep working:
``from .base_handler import NepaliBaseHandler, safe_replacement``.
"""
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["NepaliBaseHandler", "safe_replacement", "_nepali_cardinal"]

#: Devanagari digits ०-९ -> ASCII 0-9. Every regex in the pipeline already
#: matches them (``\d``/``\w`` cover the Unicode Nd class) and ``int()``
#: accepts them, so Devanagari numerals verbalize correctly on their own —
#: with ONE exception: ``_parse_amount`` decides "0,234" is a decimal and
#: not grouped thousands by comparing the whole part against the ASCII
#: literal "0", which "०" never equals. Mapping the digits before parsing
#: closes that gap without touching the shared code.
_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

_NEPALI_0_99 = [
    "शून्य", "एक", "दुई", "तीन", "चार", "पाँच", "छ", "सात", "आठ", "नौ",
    "दश", "एघार", "बाह्र", "तेह्र", "चौध",
    "पन्ध्र", "सोह्र", "सत्र", "अठार", "उन्नाइस",
    "बिस", "एक्काइस", "बाइस", "तेइस", "चौबिस",
    "पच्चिस", "छब्बिस", "सत्ताइस", "अठ्ठाइस", "उनन्तिस",
    "तिस", "एकत्तिस", "बत्तिस", "तेत्तिस", "चौँतिस",
    "पैँतिस", "छत्तिस", "सैँतिस", "अठतिस", "उनन्चालिस",
    "चालिस", "एकचालिस", "बयालिस", "त्रियालिस", "चवालिस",
    "पैँतालिस", "छयालिस", "सच्चालिस", "अठचालिस", "उनन्चास",
    "पचास", "एकाउन्न", "बाउन्न", "त्रिपन्न", "चवन्न",
    "पचपन्न", "छपन्न", "सन्ताउन्न", "अन्ठाउन्न", "उनन्साठी",
    "साठी", "एकसट्ठी", "बयसट्ठी", "त्रिसट्ठी", "चौंसट्ठी",
    "पैंसट्ठी", "छयसट्ठी", "सतसट्ठी", "अठसट्ठी", "उनन्सत्तरी",
    "सत्तरी", "एकहत्तर", "बहत्तर", "त्रिहत्तर", "चौहत्तर",
    "पचहत्तर", "छयहत्तर", "सतहत्तर", "अठहत्तर", "उनासी",
    "असी", "एकासी", "बयासी", "त्रियासी", "चौरासी",
    "पचासी", "छयासी", "सतासी", "अठासी", "उनान्नब्बे",
    "नब्बे", "एकान्नब्बे", "बयानब्बे", "त्रियान्नब्बे", "चौरान्नब्बे",
    "पन्चानब्बे", "छयान्नब्बे", "सन्तान्नब्बे", "अन्ठान्नब्बे", "उनान्सय",
]


def _nepali_0_99(n: int) -> str:
    """Get Nepali word for 0-99."""
    if 0 <= n <= 99:
        return _NEPALI_0_99[n]
    return _nepali_cardinal(n)


def _nepali_cardinal(n: int) -> str:
    """Convert integer to Nepali words using South Asian grouping."""
    if n == 0:
        return "शून्य"
    if n < 0:
        return "माइनस " + _nepali_cardinal(-n)

    parts = []

    if n >= 10_000_000:
        crore = n // 10_000_000
        n %= 10_000_000
        parts.append(f"{_nepali_0_99(crore)} करोड")

    if n >= 100_000:
        lakh = n // 100_000
        n %= 100_000
        parts.append(f"{_nepali_0_99(lakh)} लाख")

    if n >= 1000:
        hajar = n // 1000
        n %= 1000
        parts.append(f"{_nepali_0_99(hajar)} हजार")

    if n >= 100:
        saya = n // 100
        n %= 100
        parts.append(f"{_nepali_0_99(saya)} सय")

    if n > 0:
        parts.append(_nepali_0_99(n))

    return " ".join(parts)


class NepaliBaseHandler(LanguageBaseHandler):
    """
    Base class for all Nepali normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    _lang = "ne"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "दशमलव"

    def _to_cardinal(self, n: int) -> str:
        """Nepali cardinal (custom converter — no num2words support)."""
        return _nepali_cardinal(n)

    def _parse_amount(self, amount_str: str) -> tuple[int, str]:
        """Shared parsing, with Devanagari numerals folded to ASCII first.

        Nepali text mixes ०-९ and 0-9 freely. The shared parser is
        digit-script agnostic everywhere except its "a whole part of '0'
        cannot be grouped" exception, which is an ASCII literal — so
        "०,२३४" used to parse as grouped thousands (234) instead of the
        decimal (0, "234"). Folding first makes both scripts behave
        identically; the returned decimal digits stay ASCII, which
        ``_spell_digits`` reads through ``_to_cardinal`` exactly as before.
        """
        return super()._parse_amount((amount_str or "").translate(_DEVANAGARI_DIGITS))
