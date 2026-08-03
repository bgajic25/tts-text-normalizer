# Shared normalization core (`app/normalizers/common/`)

Single implementation of all handler logic that is not genuinely
language-specific, shared by all 16 language packages. English
(`app/normalizers/en/`) is the reference implementation — copy its structure.

## Non-blocking philosophy (hard requirement)

A handler must NEVER crash the pipeline:

- Every `_replace` is decorated with `@safe_replacement`: on any exception it
  logs a warning and returns the original matched string.
- `_load_json_data` returns `{}` and logs on any error.
- `_parse_amount` raises `ValueError` on unparseable input — always call
  it from inside a `@safe_replacement`-decorated `_replace`, so the
  original token is preserved verbatim (never rendered as "zero").

Preserve this in every override you write.

## How to add a language

### 1. Language base handler (`<lang>/rules/base_handler.py`)

```python
from pathlib import Path
from app.normalizers.common.base_handler import LanguageBaseHandler, safe_replacement

__all__ = ["XxxBaseHandler", "safe_replacement"]  # keep re-exporting safe_replacement!

class XxxBaseHandler(LanguageBaseHandler):
    _lang = "xx"                                        # num2words language code
    _data_path = Path(__file__).parent.parent / "data"  # the language's data dir
    decimal_word = "point"                              # spoken decimal separator
```

CRITICAL: `_lang`, `_data_path` and `decimal_word` must be **class
attributes**, not set in `__init__`. Many concrete handlers override
`__init__` without calling `super().__init__()`, so instance-attribute
initialization would silently be skipped.

Languages with custom number converters override `_to_cardinal` here
(Greek `_greek_cardinal`, Nepali `Num2Devanagari`, Croatian's
Serbian-num2words + `_serbian_to_croatian` post-processing, Maltese
`_maltese_cardinal`). All shared helpers (`_spell_digits`,
`_format_decimal`, number/measurement handlers) route every conversion
through `self._to_cardinal`, so one override covers everything.

### 2. Concrete handlers — thin subclasses

Multiple inheritance, **language base FIRST** so its `_lang`/`_data_path`/
`_to_cardinal` win in the MRO:

```python
class XxxNumberHandler(XxxBaseHandler, BaseNumberHandler):
    pass                                   # decimal_word comes from XxxBaseHandler

class XxxMultiplicationHandler(XxxBaseHandler, BaseMultiplicationHandler):
    times_word = "mal"

class XxxCurrencyHandler(XxxBaseHandler, BaseCurrencyHandler):
    conjunction = "und"

class XxxDictionaryHandler(XxxBaseHandler, BaseDictionaryHandler):
    pass

class XxxMeasurementHandler(XxxBaseHandler, BaseMeasurementHandler):
    pass
```

Keep the original public class names and constructor signatures of the
language package (e.g. `DictionaryHandler(json_filename="dictionary.json")`)
so strategy imports keep working.

### 3. What each base provides / hooks to override

**`LanguageBaseHandler`**
- `_parse_amount(str) -> (whole: int, decimal_digits: str)` — the decimal
  part is a STRING (`"3.05"` -> `(3, "05")`). Full rules in its docstring.
  Rightmost-separator logic handles both `1.234,56` and `1,234.56`; a single
  separator with 1-2 or >3 digits after it is a decimal, exactly 3 digits is
  grouping (`1.234` -> 1234). Raises `ValueError` on unparseable input
  (callers are inside `@safe_replacement`, which keeps the original token).
- `_to_cardinal(n)` — num2words with `_lang`; override for custom converters.
- `_format_decimal(whole, decimal_digits)` — "three point zero five" style,
  decimals read digit-by-digit using `decimal_word`.
- `_apply()` runs `self.pattern.sub(self._replace, text)`; forwarding to
  the next handler is done by the base `handle()` — never override it,
  implement `_apply` instead.
  The default `pattern` never matches (no-op handler).

**`BaseNumberHandler`** — set `decimal_word` (usually on the language base).

**`BaseMultiplicationHandler`** — set `times_word`.

**`BaseCurrencyHandler`** — set `conjunction`; override `pattern` /
`symbol_map` for extra symbols (sr/ru add HRK, HUF, Ft, space-grouped
amounts). `currencies.json` arrays are
`[major_sing, major_pl, minor_sing, minor_pl]`. Cents come from the first
two decimal digits right-padded with zero (`€1.5` -> 50 cents). Grammar
hooks: `_select_major_name` / `_select_minor_name` (e.g. Serbian
`value % 10 == 1 and value % 100 != 11`; Russian 6-form arrays with
`_ru_numeral_form`), `_format_major` / `_format_minor`, `_format_zero`
(Russian zero uses the genitive plural — override it). If the grammar
cannot fit these hooks, keep the language's custom `_replace` and subclass
only the language base handler.

**`BaseDictionaryHandler`** — matching convention: all-lowercase JSON keys
match case-insensitively ("bmw" matches BMW/Bmw/bmw); keys containing ANY
uppercase letter match exactly ("Wi-Fi" matches only "Wi-Fi", never "wi-fi" or
"WI-FI"). Implemented with two compiled patterns (one `IGNORECASE`, one
flagless) because scoped inline flags `(?i:...)` need Python 3.11 and this
project runs on 3.10. Longest key wins; `\b`-bounded.

**`BaseMeasurementHandler`** — accepts unit values as plain strings
(`"km": "kilometers"`) or dicts
(`"km": {"text": "kilomètres", "singular": "kilomètre", "gender": "m"}`).
Hooks: `_format_number(whole, decimal_digits, unit_info)` (French overrides
to apply `_adjust_gender`), `_select_unit_form(unit_info, whole,
decimal_digits)`, `_singularize(text)` (English overrides with -s stripping
heuristics). Decimals are read digit-by-digit like the number handler.

**Date handlers stay language-local** (formats and phrasing are language
specific). Subclass the language base handler and load
`months.json`/`ordinals.json` via `_load_json_data`. See
`en/rules/date_handler.py`; note its documented DAY-FIRST interpretation of
`D.M.YYYY` / `D/M/YYYY`.

**`BaseRangeHandler`** (`range_handler.py`)
- Reads ascending "N-M" as a spoken range before the dash cleanup destroys
  it ("0-100 km/h" -> "from 0 to 100 km/h"; numbers stay digits for the
  later handlers). Non-ascending pairs ("3-1") are treated as scores and
  left alone.
- Hooks: `from_word` / `to_word` / `from_word_alternatives` (an existing
  from-word is not duplicated: "von 0-100" -> "von 0 bis 100").
- Word insertion is enough for most languages. If the range grammar
  attaches to the endpoints (Hungarian case suffixes, Nepali
  postpositions), the suffix must close the FULL measure phrase
  ("száz kilométer per óráig", not "százig kilométer per óra"), so those
  languages build their own pattern — `LEAD_GUARD + CORE + TRAIL_GUARD`
  plus a trailing unit/currency group — and override `_replace` (not just
  `_format_range`) so the captured unit travels with the second bound.
  See `hu/rules/range_handler.py` and `ne/rules/range_handler.py`.
  **Never hand-roll the guards**: they encode a long list of shapes that
  must not be read as ranges (times, phone numbers, grouped thousands,
  chains, prefix currency symbols — see `BaseRangeHandler`).
- A subclass that sets nothing is a no-op.

**`BaseSignHandler`** (`sign_handler.py`)
- Reads a leading minus aloud before the dash cleanup deletes it
  ("-5 °C" -> "minus five degrees Celsius"). Without it a negative value
  is spoken as its POSITIVE counterpart — a meaning inversion in exactly
  the domains TTS serves (weather, finance).
- Hook: `minus_word`. A subclass that sets nothing is a no-op, so a
  language that omits this handler silently inverts negatives — every
  language must wire one in.
- The guards are shared and deliberately narrow: a sign is only a sign
  where a number may START (text start, whitespace, opening
  bracket/quote/markdown marker). Scores ("3-1"), subtraction ("5 - 3"),
  ISO dates, phone numbers and ordinal date ranges ("5.-7.") are not
  signs. Do not hand-roll these guards per language.

**`BaseCurrencyHandler.scale_words`**
- When set ("million", "Millionen", ...), "$1.5 million" is read as
  "one point five million dollars" instead of the cents reading.
  Override `_replace_scale` if the shared "number scale major-plural"
  shape is ungrammatical for the language.

### 4. Chain declaration (`<lang>/strategy.py`)

Subclass `ChainNormalizerStrategy` and list handler classes in the
`handlers` tuple — instantiation and linking are automatic. Order is part
of the contract:

```
TextPreCleanHandler        <- FIRST, language independent
  -> RangeHandler          ("0-100" -> "from 0 to 100", before dash cleanup)
  -> SignHandler           ("-5" -> "minus 5", before dash cleanup)
  -> DateHandler           (before numbers destroy dates)
  -> CurrencyHandler       (scale_words: "$1.5 million" support)
  -> MultiplicationHandler (before generic numbers)
  -> MeasurementHandler
  -> NumberHandler         (last value handler)
  -> DictionaryHandler
  -> TTSCleanupHandler     <- LAST, language independent
```

Year-inflecting languages (hr/sr/sl/ru/pl) instead run Dictionary directly
after Currency and insert their YearHandler between Measurement and Number
("100 km/h" and "5×100" must not be read as years).

`TextPreCleanHandler` strips emojis/pictographs, raw `http(s)://` URLs and
`<url>...` placeholders. `TTSCleanupHandler` (fixed order): collapse `...`,
replace all dashes with spaces (this intentionally splits num2words hyphens:
"forty-two" -> "forty two"), strip markdown `*`/`**`/`__`, remove
line-start bullets, remove quote characters, remove apostrophes NOT between
two word characters (intra-word elision like "l'heure"/"it's" survives — a
documented deviation from the Serbian-only n8n source), collapse whitespace,
trim.

Because of the dash rule, golden expectations must not contain hyphens
coming from num2words output.

### 5. Verify

- `poetry run python -m pytest tests/ -v` — your language's goldens
  (`tests/goldens/<lang>.json`) must pass; update expectations ONLY for the
  documented changes (hyphen splitting, digit-by-digit decimals, cents fix,
  date phrasing) and list every change.
- Quick smoke: `poetry run python -c "from app.main import app"`.
