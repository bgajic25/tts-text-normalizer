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
from pathlib import Path

from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["CroatianBaseHandler", "safe_replacement"]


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

    @staticmethod
    def _serbian_to_croatian(serbian_text: str) -> str:
        """Converts Serbian num2words output to Croatian.

        hiljada -> tisuća (all inflections), ekavica -> ijekavica
        (dve -> dvije, ...), milion -> milijun (all inflections).
        """
        croatian_text = re.sub(r'\bjedna hiljada\b', 'tisuću', serbian_text)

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

        return croatian_text

    def _to_cardinal(self, n: int) -> str:
        """Croatian cardinal: Serbian num2words + Croatian post-processing."""
        return self._serbian_to_croatian(super()._to_cardinal(n))

    def _to_year(self, y: int) -> str:
        """Croatian year reading (used by the local date and year handlers)."""
        serbian_text = self._num2words_year(y)
        croatian_text = re.sub(r'\bjedna hiljada\b', 'tisuću', serbian_text)
        croatian_text = croatian_text.replace("hiljade", "tisuće")
        croatian_text = croatian_text.replace("hiljada", "tisuća")
        croatian_text = croatian_text.replace("hiljadu", "tisuću")

        ijekavica_map = {
            'dve': 'dvije', 'dvesta': 'dvjesto',
            'trista': 'tristo', 'četristo': 'četiristo',
        }
        for ekavski, ijekavski in ijekavica_map.items():
            croatian_text = re.sub(rf'\b{ekavski}\b', ijekavski, croatian_text)

        return croatian_text

    @staticmethod
    def _num2words_year(y: int) -> str:
        from num2words import num2words

        return str(num2words(y, lang="sr", to="year"))
