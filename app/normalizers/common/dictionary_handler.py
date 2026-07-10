"""Shared dictionary (phrase replacement) handler."""
import re

from .base_handler import LanguageBaseHandler, safe_replacement


class BaseDictionaryHandler(LanguageBaseHandler):
    """
    Replaces phrases found in a JSON dictionary (data/dictionary.json by
    default) with their normalized spoken form.

    Matching convention:
    - ALL-LOWERCASE keys match case-insensitively:
      "bmw" matches "BMW", "Bmw" and "bmw".
    - Keys containing ANY uppercase letter match EXACTLY:
      "Wi-Fi" matches only "Wi-Fi", never "wi-fi" or "WI-FI".

    Implementation note: two compiled patterns are used (one flagless for
    exact keys, one IGNORECASE for lowercase keys) instead of scoped inline
    flags like ``(?i:...)``, which require Python 3.11+ — this project must
    run on Python 3.10.

    - Longer keys win: alternation patterns are built longest-key-first.
    - Matches are bounded by ``\\b`` so partial words are not replaced.
    - An empty/missing dictionary leaves the handler as a no-op.
    """

    dictionary_file: str = "dictionary.json"

    pattern = re.compile(r"(?!x)x")
    pattern_exact = re.compile(r"(?!x)x")

    def __init__(self, json_filename: str | None = None) -> None:
        dictionary_data = self._load_json_data(json_filename or self.dictionary_file)
        if not isinstance(dictionary_data, dict):
            self._dictionary: dict[str, str] = {}
        else:
            self._dictionary = dictionary_data

        # Keys with any uppercase letter are matched exactly; all-lowercase
        # keys are matched case-insensitively.
        self._exact_dictionary = {
            k: v for k, v in self._dictionary.items() if k != k.lower()
        }
        self._lowercase_dictionary = {
            k.lower(): v for k, v in self._dictionary.items() if k == k.lower()
        }

        if self._lowercase_dictionary:
            sorted_keys = sorted(
                self._lowercase_dictionary.keys(), key=len, reverse=True
            )
            pattern_str = "|".join(re.escape(key) for key in sorted_keys)
            self.pattern = re.compile(rf"\b({pattern_str})\b", re.IGNORECASE)

        if self._exact_dictionary:
            sorted_keys = sorted(self._exact_dictionary.keys(), key=len, reverse=True)
            pattern_str = "|".join(re.escape(key) for key in sorted_keys)
            self.pattern_exact = re.compile(rf"\b({pattern_str})\b")
        # else: keep the never-matching default patterns (no-op handler).

    def handle(self, text: str) -> str:
        # Exact-case keys first, then super().handle applies the
        # case-insensitive pattern (self.pattern) and passes the text on.
        text = self.pattern_exact.sub(self._replace_exact, text)
        return super().handle(text)

    @safe_replacement
    def _replace_exact(self, matched_phrase: str) -> str:
        normalized_phrase = self._exact_dictionary.get(matched_phrase)
        if normalized_phrase is None:
            raise ValueError(f"Phrase '{matched_phrase}' not found in dictionary.")
        return normalized_phrase

    @safe_replacement
    def _replace(self, matched_phrase: str) -> str:
        normalized_phrase = self._lowercase_dictionary.get(matched_phrase.lower())
        if normalized_phrase is None:
            raise ValueError(f"Phrase '{matched_phrase}' not found in dictionary.")
        return normalized_phrase
