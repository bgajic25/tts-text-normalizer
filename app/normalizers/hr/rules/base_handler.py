"""Croatian base handler — thin subclass of the shared common core.

``safe_replacement`` is re-exported so existing imports keep working.
Note: the previous Croatian-local ``safe_replacement`` had an extra
"all groups None -> return original" guard. It only mattered for the old
degenerate patterns (``re.compile("")`` / ``r"(?!x)"``) that matched with
zero groups; after this migration every no-op handler uses the common
never-matching default pattern, so no Croatian handler can invoke a
``_replace`` with all-None groups and the guard is no longer needed.

Croatian is not supported by num2words. The language rides on the SERBIAN
num2words backend plus the ``_serbian_to_croatian`` post-processing map
below. Everything is routed through ``_to_cardinal`` so all shared common
handlers (number, currency, measurement, multiplication) automatically
produce Croatian words.
"""
import re
from collections.abc import Callable, Mapping
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["CroatianBaseHandler", "HUNDREDS_CARDINAL", "safe_replacement"]

# Croatian cardinal round hundreds, used for every hundreds digit that is NOT
# the ordinal-bearing tail of a year. 600 is "šeststo": the Serbian num2words
# backend says "šesto", which in Croatian is the neuter ordinal "sixth".
HUNDREDS_CARDINAL: Mapping[int, str] = {
    1: "sto", 2: "dvjesto", 3: "tristo", 4: "četiristo", 5: "petsto",
    6: "šeststo", 7: "sedamsto", 8: "osamsto", 9: "devetsto",
}

# Round hundreds/thousands as GENITIVE ordinals — they carry the ending
# themselves ("600. godine" -> "šeststote", "3000. godine" -> "tritisućite").
# The feminine and neuter counterparts live in year_handler.py, the only
# handler that needs them; the genitive is shared with the date handler.
_HUNDREDS_GENITIVE: Mapping[int, str] = {
    1: "stote", 2: "dvjestote", 3: "tristote", 4: "četiristote",
    5: "petstote", 6: "šeststote", 7: "sedamstote", 8: "osamstote",
    9: "devetstote",
}
_THOUSANDS_GENITIVE: Mapping[int, str] = {
    1: "tisućite", 2: "dvijetisućite", 3: "tritisućite", 4: "četiritisućite",
    5: "pettisućite", 6: "šesttisućite", 7: "sedamtisućite",
    8: "osamtisućite", 9: "devettisućite",
}

_ONES_GENITIVE: Mapping[int, str] = {
    1: "prve", 2: "druge", 3: "treće", 4: "četvrte", 5: "pete",
    6: "šeste", 7: "sedme", 8: "osme", 9: "devete",
}
_TEENS_GENITIVE: Mapping[int, str] = {
    11: "jedanaeste", 12: "dvanaeste", 13: "trinaeste", 14: "četrnaeste",
    15: "petnaeste", 16: "šesnaeste", 17: "sedamnaeste", 18: "osamnaeste",
    19: "devetnaeste",
}
_TENS_CARDINAL: Mapping[int, str] = {
    2: "dvadeset", 3: "trideset", 4: "četrdeset", 5: "pedeset",
    6: "šezdeset", 7: "sedamdeset", 8: "osamdeset", 9: "devedeset",
}
_TENS_GENITIVE: Mapping[int, str] = {
    1: "desete", 2: "dvadesete", 3: "tridesete", 4: "četrdesete",
    5: "pedesete", 6: "šezdesete", 7: "sedamdesete", 8: "osamdesete",
    9: "devedesete",
}

# Serbian tens/hundreds that can stand directly before "jedna hiljada" and
# make it the ONES part of a bigger thousands multiplier ("sto jedna hiljada"
# = 101 000). Written in the num2words spelling, i.e. before ijekavization.
_THOUSANDS_COMPOUND_HEAD = (
    r"dvadeset|trideset|četrdeset|pedeset|šezdeset|sedamdeset|osamdeset"
    r"|devedeset|sto|dvesta|trista|četristo|petsto|šesto|sedamsto|osamsto"
    r"|devetsto"
)


class CroatianBaseHandler(LanguageBaseHandler):
    """
    A base class for all Croatian normalization handlers.

    ``_lang``/``_data_path``/``decimal_word`` are CLASS attributes on
    purpose — see LanguageBaseHandler's docstring.
    """

    # num2words has no "hr": use Serbian and convert (see _serbian_to_croatian).
    _lang = "sr"
    _data_path = Path(__file__).parent.parent / "data"
    decimal_word = "zarez"

    #: Croatian groups thousands with a space/NBSP ("35 000", "1 000 000") —
    #: it is the standard orthography, so the number/measurement patterns
    #: must read the group as ONE number instead of "trideset pet nula".
    #: Accepted cost: two space-separated 3-digit numbers ("Sobe 101 202")
    #: now read as one grouped number.
    space_grouped_thousands = True

    @staticmethod
    def _serbian_to_croatian(serbian_text: str) -> str:
        """Converts Serbian num2words output to Croatian.

        hiljada -> tisuća (all inflections), ekavica -> ijekavica
        (dve -> dvije, ...), milion -> milijun (all inflections).
        """
        # "jedna hiljada" is the STANDALONE 1000 multiplier -> "tisuću"
        # ("jedna hiljada jedan" -> "tisuću jedan"), but not when it is the
        # ones part of a bigger multiplier: 101 000 is "sto jedna tisuća" and
        # 21 000 is "dvadeset jedna tisuća". The unconditional rewrite read
        # those as "sto tisuću" / "dvadeset tisuću" — a lost hundred/ten and
        # a broken agreement. Rewriting the compound first leaves only the
        # standalone occurrences for the second pass.
        croatian_text = re.sub(
            rf'\b({_THOUSANDS_COMPOUND_HEAD}) jedna hiljada\b',
            r'\1 jedna tisuća',
            serbian_text,
        )
        croatian_text = re.sub(r'\bjedna hiljada\b', 'tisuću', croatian_text)

        croatian_text = croatian_text.replace("hiljade", "tisuće")
        croatian_text = croatian_text.replace("hiljada", "tisuća")
        croatian_text = croatian_text.replace("hiljadu", "tisuću")

        ijekavica_map = {
            'dve': 'dvije', 'dvesta': 'dvjesto',
            'trista': 'tristo', 'četristo': 'četiristo',
        }
        for ekavski, ijekavski in ijekavica_map.items():
            croatian_text = re.sub(rf'\b{ekavski}\b', ijekavski, croatian_text)

        # Croatian "milijun/milijuna/milijuni" vs Serbian "milion/..."
        croatian_text = re.sub(r'\bmiliona\b', 'milijuna', croatian_text)
        croatian_text = re.sub(r'\bmilioni\b', 'milijuni', croatian_text)
        croatian_text = re.sub(r'\bmilion\b', 'milijun', croatian_text)

        # 600 is "šeststo" in Croatian; the Serbian backend emits "šesto",
        # which is the neuter ordinal "sixth". num2words only ever produces
        # this token for a round-hundred 600, so the rewrite is unambiguous.
        croatian_text = re.sub(r'\bšesto\b', 'šeststo', croatian_text)

        return croatian_text

    def _to_cardinal(self, n: int) -> str:
        """Croatian cardinal: Serbian num2words + Croatian post-processing."""
        return self._serbian_to_croatian(super()._to_cardinal(n))

    @staticmethod
    def _hr_numeral_form(n: int) -> int:
        """0 = singular (n ends in 1), 1 = paucal (ends in 2-4), 2 = 5+ —
        with the usual 11-14 exception ("jedanaest kilometara"). Used by the
        measurement and currency handlers to pick the declined noun form."""
        if n % 10 == 1 and n % 100 != 11:
            return 0
        if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
            return 1
        return 2

    def _to_year(self, y: int) -> str:
        """Croatian CARDINAL year reading ("2500" -> "dvije tisuće petsto").

        Shares ``_serbian_to_croatian`` with ``_to_cardinal`` so the two paths
        can never disagree (they used to: only the cardinal path knew 600 is
        "šeststo")."""
        return self._serbian_to_croatian(self._num2words_year(y))

    @staticmethod
    def _num2words_year(y: int) -> str:
        from num2words import num2words

        return str(num2words(y, lang="sr", to="year"))

    def _compose_year_ordinal(
        self,
        y: int,
        thousands_ordinal: Mapping[int, str],
        hundreds_ordinal: Mapping[int, str],
        remainder_ordinal: Callable[[int], str],
    ) -> str:
        """Croatian year ordinal in the case described by the given tables.

        Only the LAST component of the year takes the ordinal ending; every
        component before it stays cardinal:
            2500 -> "dvije tisuće petstota"   (round hundred is the tail)
            2999 -> "dvije tisuće devetsto devedeset deveta"
            9999 -> "devet tisuća devetsto devedeset deveta"
            3000 -> "tritisućita"             (round thousand: one compound)

        Raises ValueError when a component has no reading, so the caller's
        ``except`` keeps the original token (the non-blocking contract).
        """
        thousands, hundreds, remainder = y // 1000, (y % 1000) // 100, y % 100
        if remainder == 0 and hundreds == 0:
            if not thousands:
                raise ValueError(f"year {y} has no readable component")
            return thousands_ordinal[thousands]

        parts: list[str] = []
        if thousands:
            parts.append(self._to_cardinal(thousands * 1000))
        if remainder == 0:
            parts.append(hundreds_ordinal[hundreds])
            return " ".join(parts)
        if hundreds:
            parts.append(HUNDREDS_CARDINAL[hundreds])
        tail = remainder_ordinal(remainder)
        if not tail:
            # An empty tail used to be joined in silently, which is how
            # "2100." became "dvije tisuće ." — refuse it instead.
            raise ValueError(f"no ordinal reading for {remainder} in year {y}")
        parts.append(tail)
        return " ".join(parts)

    def _to_year_genitive(self, y: int) -> str:
        """Genitive year ordinal ("2023" -> "dvije tisuće dvadeset treće").

        Lives here because both the date handler ("12.05.2023.") and the year
        handler ("2023. godine") need exactly this form.
        """
        return self._compose_year_ordinal(
            y, _THOUSANDS_GENITIVE, _HUNDREDS_GENITIVE, self._ordinal_genitive
        )

    @staticmethod
    def _ordinal_genitive(n: int) -> str:
        """Genitive ordinal for 1-99, the only range a year tail can hold."""
        if 1 <= n <= 9:
            return _ONES_GENITIVE[n]
        if n == 10:
            return _TENS_GENITIVE[1]
        if 11 <= n <= 19:
            return _TEENS_GENITIVE[n]
        tens, ones = n // 10, n % 10
        if 20 <= n <= 99:
            if ones == 0:
                return _TENS_GENITIVE[tens]
            return f"{_TENS_CARDINAL[tens]} {_ONES_GENITIVE[ones]}"
        return ""
