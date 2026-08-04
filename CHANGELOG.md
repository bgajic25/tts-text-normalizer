# Change Log

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/)
and this project adheres to [Semantic Versioning](http://semver.org/).

## [1.2.0] - 2026-08-03

### Added
- **Range reading, all 16 languages**: ascending numeric ranges survive dash cleanup and are spoken as ranges — "0-100 km/h" → "from zero to one hundred kilometers per hour" / "od nula do sto kilometara na sat" / "nullától száz kilométer per óráig" (Hungarian uses vowel-harmony case suffixes, and reads acceleration contexts with the delative/sublative pair; Nepali uses postpositions; Russian repairs the genitive case inside "от … до …"). An existing from-word is reused, not duplicated ("von 0-100" → "von 0 bis 100"). Non-ascending pairs ("3-1") are treated as scores and left alone, as are times ("10:00-11:30"), prefix-symbol amounts ("$5-10"), space/NBSP-grouped thousands ("1 000-2 000"), decimal pairs, ISO dates, longer chains ("0-100-200", "1 - 2 - 3"), phone numbers ("555-1234") and dashes across a line break (markdown bullets). Shared `BaseRangeHandler` + one thin subclass per language. Polish keeps its range case in the backlog: the bounds require genitive cardinals that num2words cannot produce for Polish — documented, not blessed.
- **Scaled currency amounts, all 16 languages**: "$1.5 million" reads as "one point five million dollars" instead of the cents reading "one dollar and fifty cents million" (`scale_words` hook on the shared currency handler; French overrides the shape for "millions **d'**euros", Maltese for its construct-state numerals).
- **Grammar corpus grew to 28 canonical phenomena** (new `28-currency-scale` case in all 16 languages) and the backlog is now enforced by tests: `tests/test_backlog_accuracy.py` fails when a backlog `current` recording goes stale or when a fixed case is not moved to the asserted corpus.
- **Non-blocking contract is now directly tested** (`tests/test_nonblocking_contract.py`): failing replacements, missing data files and internal API errors all preserve the input, as advertised.
- **Negative numbers are spoken as negative**: a leading minus is now read aloud ("-5 °C" → "minus five degrees Celsius") instead of being deleted with the other dashes, which silently inverted the meaning in weather, finance and temperature text. Both notations work — the suffix code ("-250 EUR") and the prefix symbol ("-$250"), which matters most in finance. A dash only counts as a sign when nothing numeric precedes it, so scores ("3-1"), subtraction ("5 - 3"), ISO dates and ranges are untouched.
- **Space-grouped thousands outside currency**: "1 000 km" read as "one zero kilometers" everywhere except the currency path. Languages whose typography uses space/NBSP grouping (fr, ru, pl, sl, hr, sr, hu) now opt in via `space_grouped_thousands`, and the number and measurement handlers accept the grouped form.
- **Native-script unit abbreviations**: Russian Cyrillic ("100 км/ч") and Greek ("χλμ") abbreviations are recognized instead of reaching the TTS engine as raw letters.
- **Markup no longer changes how a value is read**: a sign wrapped in markdown or typographic quotes (`**-12 °C**`, `„-5 °C“`) was deleted with the wrapper and the value spoken as POSITIVE — the wrappers are stripped later, so the sign was never recognized. Markdown underline hid values entirely (`__5 km__` reached the engine as raw digits, because `_` is a word character); it is now removed before parsing, while `*` stays for the multiplication handler.
- **No quadratic paths left on request text**: the bullet rule (34 s for 40 kB of newlines), the measurement pattern in space-grouping languages (3.2 s for 40 kB) and the Hungarian suffix handler (16 s) were each rescanning from every position. All are linear now (≤ 80 ms), and the shared `_number_guards()` helper means a handler that builds its own numeric pattern composes the guards instead of hand-rolling them — the drift that caused this.
- **Year rule no longer splits decimals**: `hr`/`pl`/`ru`/`sl`/`sr` guarded against a following period but not a comma — their decimal separator — so "100,5" became "sto,pet" with a raw comma reaching the TTS engine.
- **Scale words accept grouped amounts**: "35 000 milijuna €" reproduced the exact "trideset pet nula" bug the grouping work had fixed, because the scale pattern kept its own narrower number token.
- **`<url>` placeholder no longer eats adjacent text**: the unanchored pattern consumed whatever was glued to it ("<url>-5" returned empty output) and swallowed sentence-final punctuation.
- **Version is exposed and cannot drift**: the OpenAPI schema now reports the real service version (it advertised `0.1.0` before), sourced from `app.__version__` with a test asserting it matches `pyproject.toml`.
- **Request observability**: every response carries an `X-Request-ID` header (incoming IDs honored) and one access-log line with method, path, status and duration.

### Fixed
- **German scale abbreviations**: "€2,5 Mrd." fell to the cents reading — "zwei Euro und fünfzig Cent Mrd.", two euros fifty in place of two and a half billion, in the dominant spelling of German financial text. "Mio."/"Mrd." (and the dotless headline variants) are now recognized and expanded to the spoken form with number agreement ("€1 Mio." → "eine Million Euro"); "Billion"/"Billionen" had the same gap and are now covered ("Bio." stays out — "Bio" is a common free-standing word). The shared scale pattern tries longer alternatives first and accepts a dot-final abbreviation, so no raw "Mrd." or stray period reaches the engine.
- **Polish `zł`**: the most common Polish currency marker was matched by neither the pattern nor `symbol_map` — "15 zł" reached the engine with the currency as raw letters. It now reads "piętnaście złotych", with the 1 / 2–4 / 5+ noun forms, grosze decimals ("19,99 zł"), space-grouped amounts ("1 500 zł") and scale words ("2 miliony zł") all covered.
- **English currency data**: CHF had a pattern match but no names; AUD/CAD had names but no pattern — all three now normalize ("500 CHF", "500 CAD", "500 AUD").
- **French elision** no longer applies to non-eliding number words (onze, huit, …); centralized as `_elide_de` with an exception list ("d'yens" bug fixed).
- **Greek gender agreement for thousands**: a feminine currency amount now reads "χίλιες τριακόσιες" rather than the neuter "χίλια τριακόσια" (the fix applies on the currency path, where the amount's gender is known; a bare "1300 λίρες" has no gender context for the generic number handler and is unchanged).
- **Russian feminine/decimal agreement**: the dead post-chain regexes were rewritten and now work ("2,6 секунды" → "две запятая шесть секунды").
- **Croatian round-hundred year ordinals**: 600 read as the non-word "šestote"; now "šeststote" (explicit ordinal hundreds maps, all of 100–900 in every case form verified), and year-2000 dates read "dvijetisućite", agreeing with the year-handler path.
- **Maltese numeral grammar**: adnominal forms before scale words ("tliet miljuni", not "tlitt miljuni"), "mitt kilometru" (100 + singular noun) instead of "mija kilometri", and the numeral placed after the noun with gender agreement ("kilometru wieħed", "sekonda waħda").
- **Portuguese scale words are European**: "mil milhões" (10⁹) and "bilião/biliões" (10¹²) replace the Brazilian "bilhão/bilhões" in an otherwise European-Portuguese normalizer.
- **Nepali postpositions attach to their host** ("शून्यदेखि … घण्टासम्म"), as standard orthography requires, via a post-chain pass that runs after the numbers are verbalized.
- **Serbian/Croatian date handling aligned**: year 2000 inflects in dates ("dvehiljadite"), and dates no longer gain a period mid-sentence; year-handler edge cases (2000, 1905, 3-digit years) are tested.
- **Serbian-origin data cleaned out of the other 15 languages**: the `km/č` unit key (Serbian notation) removed everywhere except Serbian; the dead `4K` key removed from all 16 `measurements.json`.
- **URL removal keeps sentence punctuation** ("see https://x.co." keeps its period, "(https://x.co)" stays balanced) and **paragraph breaks survive cleanup** (TTS engines pause on them; previously every newline collapsed to a space).
- Warning logs now truncate oversized matched text (a 15 kB bad token used to produce ~260 kB of logs).

### Changed
- **Strategies are declarative**: the 16 near-identical `strategy.py` files (1,014 lines of copy-paste chain wiring) are now one `handlers` tuple each over a shared `ChainNormalizerStrategy` (585 lines total, including the new range handlers they now also declare). Behavior verified identical by the full corpus.
- **Handler naming unified**: Serbian, Croatian and Russian handler classes now use the prefixed convention every other language uses (`SerbianYearHandler`, `RussianDateHandler`, …).

## [1.1.0] - 2026-08-03

### Fixed
- **Measurement/currency regex DoS + digit-stealing**: the shared measurement pattern now matches the number atomically, and the currency suffix patterns (shared base plus all 15 language overrides) gained a mid-number start guard — narrow (`(?<!\d)(?<!\d[.,])`) so compact lists like "10%,20%,30%" still normalize fully. The space-grouping currency patterns (`fr`/`ru`/`pl`) additionally guard against digit+space starts and no longer accept newlines/tabs as digit grouping. Previously a long digit/separator run ("5,5,5,…") triggered quadratic backtracking in the measurement pattern (~5 s for 10 kB of input, reachable through the API in all 16 languages), a plain digit run did the same in the currency pattern (~8 s for 9 kB), space-grouped runs did the same in `fr`/`ru`/`pl`, and digit-leading units could steal digits from the number ("24K gold" → "two 4K gold"). A 10 kB pathological input now normalizes in ~10 ms.
- **Russian sentence-final numbers**: the Russian year handler no longer applies the Serbian "YYYY." ordinal-period convention (which does not exist in Russian orthography). "Он набрал 1000. Это рекорд." previously became "Он набрал тысячного Это рекорд." — sentence period deleted and the number misread as a genitive ordinal year. Bare "NNNN." now stays a cardinal and keeps its period; "в YYYY." keeps the prepositional year reading, "с/со/до/после YYYY." keep the elliptical genitive year reading, and the period is always kept.
- **Unparseable numbers are preserved, not zeroed**: `_parse_amount` now raises on garbage input instead of returning `(0, "")`, so `@safe_replacement` keeps the original token verbatim. Previously "version 1,2.3.4 released" became "version zero released".
- **Grammar corpus honesty**: the `23-range-dash` cases for `de`/`fr`/`hu`/`it` asserted the known-broken lost-range output as correct; they are now in `tests/grammar/backlog/` with the correct expected forms, matching the other 12 languages.

### Added
- **Degradation signal**: `POST /api/v1/{lang}/normalize` responses now include `applied` (false when the text was echoed back unnormalized) and `detail` (the reason), so callers can detect silent degradation. Additive change; existing consumers of `normalized_text` are unaffected.
- **Input bounds**: `text` is capped at 10,000 characters (422 beyond that) and request bodies over 1 MB are rejected with 413 before parsing (Content-Length is checked up front, and chunked bodies without Content-Length are aborted while streaming as soon as they exceed the cap) — normalization is CPU-bound, and unbounded input allowed one request to stall the worker (including `/health`).
- **Logging configuration**: the app now configures the root logger at startup (respecting external configs), so handler warnings/errors and the startup line actually reach stderr under uvicorn instead of being dropped.

### Changed
- **Handler chain forwarding is now enforced by the base class**: handlers implement `_apply(text)` and `NormalizationHandler.handle()` does the forwarding, replacing three coexisting manual forwarding idioms. A handler can no longer silently break the chain by forgetting to forward. Internal refactor; no behavior change.

## [1.0.0] - 2026-07-11

First public release.

### Added
- Text normalization for **16 languages**: `ca`, `de`, `el`, `en`, `es`, `fr`, `hr`, `hu`, `it`, `mt`, `ne`, `pl`, `pt`, `ru`, `sl`, `sr`
- Normalization of numbers, dates, years, currencies, measurement units and multiplications into their spoken-word form, tuned for TTS pipelines
- Pluggable architecture: one `NormalizerStrategy` per language building a Chain of Responsibility of `NormalizationHandler`s over a shared core (`app/normalizers/common/`) — new languages are thin subclasses plus JSON data files
- Language-specific grammar support: year case inflection (`hr`, `sr`, `sl`, `ru`, `pl`), gender agreement (`es`, `pt`, `ca`, `fr`, `ru`, `pl`, `el`), Slovenian dual forms, Hungarian vowel-harmony suffixes, French/Italian/Catalan elision, custom number converters where `num2words` has no support (`el`, `mt`, `ne`)
- `TextPreCleanHandler` (first in every chain): emoji/pictograph, raw URL and `<url>` placeholder removal
- `TTSCleanupHandler` (last in every chain): dash/hyphen splitting, markdown/bullet/quote stripping, whitespace normalization
- Per-language pronunciation dictionaries (`data/dictionary.json`): all-lowercase keys match case-insensitively, keys with an uppercase letter match exactly
- FastAPI microservice with a **non-blocking contract**: `POST /api/v1/{lang}/normalize` never errors at runtime — unsupported language, internal failure and empty text all return HTTP 200 with the original text echoed back and a server-side log
- `GET /api/v1/languages` and `GET /health` endpoints
- Test suite: per-language golden files, a 27-case grammar corpus across all 16 languages, API contract tests and shared-core unit tests
- Multi-stage Docker image (`python:3.10-slim-bookworm`, non-root user, `HEALTHCHECK` on `/health`)
- CI via GitHub Actions: `ruff`, `mypy` and `pytest` on pushes and pull requests
