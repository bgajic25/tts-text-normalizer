"""Shared base for all language-specific normalization handlers.

Non-blocking philosophy (hard project requirement): a normalization handler
must NEVER crash the pipeline. Every replacement is wrapped in
``@safe_replacement`` (returns the original matched text on any error) and
data loading returns ``{}`` on any error. ``_parse_amount`` raises
``ValueError`` on unparseable input — its callers are always inside a
``@safe_replacement``-decorated ``_replace``, so the original token is kept
verbatim (never rendered as "zero").
"""
import functools
import json
import logging
import re
from collections.abc import Callable
from pathlib import Path
from re import Match
from typing import Any

from app.normalizers.base import NormalizationHandler

logger = logging.getLogger(__name__)


def safe_replacement(func: Callable[..., str]) -> Callable[..., str]:
    """
    Decorator to safely execute a replacement function for re.sub.
    If any exception occurs during the transformation, it logs the error
    and returns the original matched string, preventing a crash.
    """

    @functools.wraps(func)
    def wrapper(self: "LanguageBaseHandler", match: Match[str]) -> str:
        original_string = match.group(0)
        try:
            return func(self, *match.groups())
        except Exception as e:
            logger.warning(
                f"Failed to normalize '{_truncate(original_string)}' using "
                f"{self.__class__.__name__}. "
                f"Error: {e}. Returning original string."
            )
            return original_string

    return wrapper


def _truncate(text: str, limit: int = 200) -> str:
    """Bounds a string destined for a log message. A single pathological
    input can match kilobytes of text; logging it whole multiplies the
    payload into the logs."""
    if len(text) <= limit:
        return text
    return f"{text[:limit]}… [{len(text)} chars total]"


class LanguageBaseHandler(NormalizationHandler):
    """
    Base class for every language-specific normalization handler.

    IMPORTANT — class attributes, not instance attributes:
    ``_lang`` and ``_data_path`` MUST be set as CLASS attributes on the
    per-language base handler (e.g. ``EnglishBaseHandler``). Many concrete
    handlers override ``__init__`` WITHOUT calling ``super().__init__()``,
    so any instance-attribute initialization here would silently be skipped.
    Class attributes are always visible regardless of ``__init__`` chains.

    Per-language subclasses set:
    - ``_lang``: two-letter code passed to num2words (e.g. "en").
    - ``_data_path``: ``Path(__file__).parent.parent / "data"`` of the
      language package.
    - ``decimal_word``: the spoken decimal separator ("point", "Komma",
      "virgule", ...). Used by ``_format_decimal``.

    Languages with custom number converters (Greek, Nepali, Croatian, Maltese)
    override ``_to_cardinal`` instead of relying on num2words.
    """

    _lang: str = ""
    # Overridden by every language base handler; the default points at this
    # directory so a forgotten override fails soft (missing file -> {}).
    _data_path: Path = Path(__file__).parent

    # Default pattern never matches, so a handler without a pattern is a no-op
    # instead of calling the unimplemented ``_replace`` on every position.
    pattern: re.Pattern[str] = re.compile(r"(?!x)x")

    # Spoken word between the whole part and the digit-by-digit decimals.
    decimal_word: str = ""

    #: Whether the language groups thousands with a space or NBSP
    #: ("35 000", standard in fr/ru/pl/sl/hr/sr/hu). Opt-in, because it
    #: makes two space-separated 3-digit numbers ("Rooms 101 202") read as
    #: one grouped number — a fair trade only where the convention is real.
    #: ``_parse_amount`` already strips the separators; this only widens
    #: what the number/measurement patterns capture.
    space_grouped_thousands: bool = False

    @classmethod
    def _number_token(cls) -> str:
        """Regex for one numeric token, honoring ``space_grouped_thousands``.

        Grouped alternative first (longest match wins): "35 000,50".
        """
        plain = r"\d+(?:[.,]\d+)*"
        if not cls.space_grouped_thousands:
            return plain
        grouped = r"\d{1,3}(?:[ \u00A0]\d{3})+(?:[.,]\d+)?"
        return f"(?:{grouped}|{plain})"

    @classmethod
    def _number_guards(cls) -> str:
        """Lookbehinds that stop a numeric pattern from starting INSIDE a
        number, which is both wrong and quadratic.

        Any handler that builds its own numeric pattern must compose this
        instead of hand-rolling the guards — every time one was rewritten
        locally, a language drifted and reintroduced the bug.

        The digit-space guard applies only to
        ``space_grouped_thousands`` languages: there a space can be part
        of the number, so without it every 3-digit group of a long
        "123 123 ..." run is a fresh match attempt that rescans the rest
        (measured: 3.2 s for 40 kB, 3 ms with it). Elsewhere a space just
        separates two numbers and the guard would wrongly suppress
        "000 km" in "1 000 km".
        """
        guards = r"(?<!\d)(?<!\d[.,])"
        if cls.space_grouped_thousands:
            guards += r"(?<!\d )(?<!\d\u00A0)"
        return guards

    @classmethod
    def _load_json_data(cls, filename: str) -> Any:
        """Loads a JSON file from the language's data directory.

        Returns {} and logs on ANY error — never raises (non-blocking)."""
        try:
            with open(cls._data_path / filename, encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(
                f"Failed to load data from {filename} (lang='{cls._lang}'): {e}"
            )
            return {}

    def _apply(self, text: str) -> str:
        """Applies the handler's regex substitution (``pattern`` -> ``_replace``)."""
        return self.pattern.sub(self._replace, text)

    def _replace(self, match: Match[str]) -> str:
        """
        The core replacement logic to be implemented by subclasses.
        This method is what's called by re.sub for each match.
        It should be decorated with @safe_replacement.
        """
        raise NotImplementedError("Subclasses must implement the _replace method.")

    def _parse_amount(self, amount_str: str) -> tuple[int, str]:
        """
        Parses a numeric string into ``(whole, decimal_digits_string)``.

        The decimal part is returned as a STRING of digits so callers can
        read it digit-by-digit ("3.05" -> (3, "05")) or interpret it as
        cents ("1.5" -> (1, "5") -> 50 cents).

        Rules (spaces and NBSP are stripped first):
        - no separator                          "1234"      -> (1234, "")
        - both "." and "," present: the RIGHTMOST occurrence is the decimal
          separator, the other one is grouping  "1.234,56"  -> (1234, "56")
                                                "1,234.56"  -> (1234, "56")
        - one separator type, multiple times: grouping
                                                "1.234.567" -> (1234567, "")
        - one separator, single occurrence:
            * exactly 3 digits after -> grouping "1.234"    -> (1234, "")
              (exception: a whole part of "0" or "" cannot be grouped,
               so "0.234" -> (0, "234"))
            * 1-2 digits after -> decimal        "3.05"     -> (3, "05")
            * >3 digits after -> decimal         "3.14159"  -> (3, "14159")
              (fixes the bug where "3.14159" became the integer 314159)
        - trailing separator                    "123."      -> (123, "")
        - unparseable input -> raises ValueError (with a warning log).
          Callers are always inside a ``@safe_replacement``-decorated
          ``_replace``, so the original token is preserved verbatim.
          (Previously this returned (0, "") — which made the pipeline
          replace unparseable tokens with the word "zero".)
        """
        try:
            clean = (amount_str or "").strip().replace(" ", "").replace("\u00A0", "")
            if not clean:
                raise ValueError("empty amount")

            has_dot = "." in clean
            has_comma = "," in clean

            if not has_dot and not has_comma:
                return int(clean), ""

            if has_dot and has_comma:
                # Rightmost separator is the decimal separator.
                dec_sep = "." if clean.rfind(".") > clean.rfind(",") else ","
                group_sep = "," if dec_sep == "." else "."
                whole_part, _, dec_part = clean.rpartition(dec_sep)
                whole_part = whole_part.replace(group_sep, "")
                if dec_part and not dec_part.isdigit():
                    raise ValueError(f"non-numeric decimal part {dec_part!r}")
                return (int(whole_part) if whole_part else 0), dec_part

            # Only one separator type present.
            sep = "." if has_dot else ","
            if clean.count(sep) > 1:
                # Multiple occurrences -> grouping separators.
                return int(clean.replace(sep, "")), ""

            whole_part, _, dec_part = clean.partition(sep)
            if not dec_part:
                if not whole_part:
                    raise ValueError("separator without digits")
                # Trailing separator: "123."
                return int(whole_part), ""
            if not dec_part.isdigit():
                raise ValueError(f"non-numeric decimal part {dec_part!r}")
            if len(dec_part) == 3 and whole_part not in ("", "0"):
                # Exactly 3 digits after a single separator -> grouping.
                return int(whole_part + dec_part), ""
            # 1-2 digits, or >3 digits, or a "0."-prefixed value -> decimal.
            return (int(whole_part) if whole_part else 0), dec_part
        except (ValueError, TypeError, AttributeError) as e:
            logger.warning(
                f"Could not parse amount '{_truncate(amount_str or '')}': "
                f"{_truncate(str(e))}"
            )
            raise ValueError(
                f"unparseable amount {_truncate(amount_str or '')!r}"
            ) from e

    def _to_cardinal(self, n: int) -> str:
        """Converts an integer to words. Default: num2words with self._lang.

        Languages with custom converters (el, ne, hr, mt) override this."""
        from num2words import num2words

        # num2words is untyped (returns Any); str() pins the declared type.
        return str(num2words(n, lang=self._lang))

    def _spell_digits(self, digits: str) -> str:
        """Reads a string of digits individually: "05" -> "zero five"."""
        return " ".join(self._to_cardinal(int(d)) for d in digits)

    def _format_decimal(self, whole: int, decimal_digits: str) -> str:
        """Formats a parsed amount as spoken text.

        "3", "05" -> "three point zero five" (decimal_word == "point").
        Without decimal digits, just the cardinal of the whole part.
        """
        whole_text = self._to_cardinal(whole)
        if not decimal_digits:
            return whole_text
        parts = [whole_text]
        if self.decimal_word:
            parts.append(self.decimal_word)
        parts.append(self._spell_digits(decimal_digits))
        return " ".join(parts)
