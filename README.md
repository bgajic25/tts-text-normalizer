# tts-text-normalizer

[![CI](https://github.com/bgajic25/tts-text-normalizer/actions/workflows/ci.yml/badge.svg)](https://github.com/bgajic25/tts-text-normalizer/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Language](https://img.shields.io/badge/Language-Python%203.10%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/Framework-FastAPI-green.svg)](https://fastapi.tiangolo.com/)
[![Code Style](https://img.shields.io/badge/Code%20Style-Ruff-black.svg)](https://github.com/astral-sh/ruff)

**Multilingual text normalization for TTS pipelines.** Converts numbers, dates, years, currencies, measurement units and other non-lexical tokens into their spoken-word form — `25.12.2023` → *"the twenty fifth of December two thousand and twenty three"* — so a text-to-speech engine reads them correctly. Ships as a FastAPI microservice and is usable directly from Python.

**16 languages** are currently supported:

| Language | Code | Notes |
|----------|------|-------|
| Croatian | `hr` | Full normalization with year case inflection |
| Serbian | `sr` | Full normalization with year case inflection |
| German | `de` | Full normalization |
| Hungarian | `hu` | Full normalization with vowel harmony suffixes |
| Italian | `it` | Full normalization with elision |
| Russian | `ru` | Full normalization with year case inflection |
| English | `en` | Full normalization |
| Spanish | `es` | Full normalization with gender agreement |
| French | `fr` | Full normalization with elision |
| Portuguese | `pt` | Full normalization with gender agreement |
| Catalan | `ca` | Full normalization with elision |
| Polish | `pl` | Full normalization with year case inflection |
| Slovenian | `sl` | Full normalization with year case inflection and dual forms |
| Greek | `el` | Full normalization with custom number converter (gender-aware) |
| Maltese | `mt` | Full normalization with custom Semitic number system |
| Nepali | `ne` | Full normalization with custom converter (Devanagari, South Asian grouping) |

> **What does "year case inflection" mean?** In several Slavic languages a word changes its *ending* depending on the grammatical case the sentence requires — that change is called **inflection**. A year is written the same way everywhere (`2023.`), but must be *spoken* with different endings: Serbian `u 2023. godini` → *"u dve hiljade dvadeset **trećoj** godini"* (locative), but `2023. godine` → *"dve hiljade dvadeset **treće** godine"* (genitive). Languages marked with year case inflection pick the correct ending from the surrounding words instead of always emitting one fixed form.

## Key Features

-   **Multi-Language by Design**: The architecture is built on a Strategy pattern, allowing new languages to be added as self-contained modules without modifying the core service. A language's pipeline is a declarative tuple of handler classes (`ChainNormalizerStrategy`).
-   **Range and scale reading**: ascending numeric ranges are spoken as ranges ("0-100 km/h" → *"from zero to one hundred kilometers per hour"*, "od nula do sto", "nullától száz kilométer per óráig") instead of losing their meaning to dash cleanup, and scaled currency amounts are read correctly ("$1.5 million" → *"one point five million dollars"*, not "one dollar and fifty cents million").
-   **Extensible Rule Engine**: Each language's normalization logic is implemented using a Chain of Responsibility pattern, making it easy to add, remove, or reorder normalization rules.
-   **Clean & Modern Stack**: Built with FastAPI, Pydantic, and Poetry for a modern, type-safe, and dependency-managed Python environment.
-   **Production-Ready**: Comes with a multi-stage `Dockerfile` for building small, secure, and efficient container images.
-   **Self-Documenting API**: Leverages FastAPI's automatic generation of OpenAPI and ReDoc documentation.

## Architecture Overview

The service is built on three key design patterns:

1.  **Strategy Pattern**: The top-level pattern. Each language (e.g., Serbian) is a concrete `NormalizerStrategy`. The API layer doesn't know the details of any language; it simply asks for the correct strategy.
2.  **Factory Pattern**: A `NormalizerFactory` is responsible for discovering and instantiating the correct language `Strategy` based on a language code (e.g., `"sr"`).
3.  **Chain of Responsibility Pattern**: Within each strategy, a series of `NormalizationHandler` objects are linked together. Each handler is responsible for one specific rule (e.g., `DateHandler`, `CurrencyHandler`). Text is passed through the chain, and each handler applies its transformation in a predefined order.

### Shared Core: `app/normalizers/common/`

All handler logic that is not genuinely language-specific lives **once** in the shared `app/normalizers/common/` package:

-   **`LanguageBaseHandler`** (`base_handler.py`): the base class for every language handler. Provides the `@safe_replacement` decorator (a failed replacement logs and returns the original match — never crashes), fault-tolerant JSON data loading, the decimal-aware `_parse_amount`, `_to_cardinal` (num2words by default), and digit-by-digit decimal formatting (`"3.05"` → `"three point zero five"`).
-   **Shared rule bases**: `BaseNumberHandler`, `BaseCurrencyHandler`, `BaseMultiplicationHandler`, `BaseDictionaryHandler`, `BaseMeasurementHandler` — each with small hooks (grammatical forms, conjunction words, unit singularization, …) for language overrides.
-   **`TextPreCleanHandler`** — language-independent, runs **first** in every chain: strips emojis/pictographs, raw URLs, and `<url>` placeholders before any parsing handler sees the text.
-   **`TTSCleanupHandler`** — language-independent, runs **last** in every chain: collapses multi-dots, splits all dashes/hyphens into spaces (including num2words hyphens: `"forty-two"` → `"forty two"`), removes markdown bold/underline markers, bullet characters, quotes, and loose apostrophes, and normalizes whitespace for TTS.

Each language package is a set of **thin subclasses** of these bases (e.g. `class SpanishNumberHandler(SpanishBaseHandler, BaseNumberHandler)`). Only genuinely language-specific logic stays local:

-   year case inflection for `hr`/`sr`/`ru`/`pl`/`sl` (`year_handler.py`),
-   gender agreement (`es`/`pt`/`ca`/`fr`/`ru`/`pl`, Greek's gender-aware converter),
-   custom number converters where num2words has no support (`el`, `mt`, `ne`) or needs post-processing (`hr` uses Serbian num2words plus ijekavica conversion),
-   Hungarian vowel-harmony suffix handling (`HungarianSuffixHandler`).

See [`app/normalizers/common/README.md`](app/normalizers/common/README.md) for the full hook reference and add-a-language guide.

### Handler Chain

Every chain starts with `TextPreCleanHandler` and ends with `TTSCleanupHandler`. In between, the languages use one of these configurations:

**Group A** (languages with year case inflection — HR, SR, SL, RU, PL):
```
PreClean → Range → Sign → Date → Currency → Dictionary → Multiplication → Measurement → Year → Number → TTSCleanup
```

**Group B** (all other languages — DE, HU, IT, EN, ES, FR, PT, CA, EL, MT, NE):
```
PreClean → Range → Sign → Date → Currency → Multiplication → Measurement → Number → Dictionary → TTSCleanup
```

Hungarian additionally inserts its `HungarianSuffixHandler` between Dictionary and TTSCleanup (vowel-harmony adjustment of suffixes once numbers are spelled out).

## API Documentation

Once the service is running, the interactive API documentation is available at:

-   **Swagger UI**: [`http://localhost:8000/docs`](http://localhost:8000/docs)
-   **ReDoc**: [`http://localhost:8000/redoc`](http://localhost:8000/redoc)

### Non-Blocking Contract

The `/normalize` endpoint **never returns an error for runtime conditions**. It is designed to sit inside larger pipelines (e.g. TTS pre-processing) that must not be blocked by a normalization problem:

-   **Unsupported language** (e.g. `xx`): HTTP `200` with the original text echoed back unchanged, plus a server-side warning log.
-   **Internal failure** (handler crash, bad data file): HTTP `200` with the original text echoed back unchanged, plus a server-side error log with traceback.
-   **Empty text**: allowed — HTTP `200`, echoed back unchanged.
-   Language codes are **case-insensitive** (`sr`, `SR`, and `Sr` are equivalent).

Degraded responses are **marked, not silent**: whenever the original text is echoed back without normalization, the response carries `"applied": false` and a human-readable `"detail"`, so callers can monitor for silent degradation (e.g. a language-code typo shipping unnormalized text to the TTS engine).

The only errors a client can receive are for malformed requests: HTTP `422 Unprocessable Entity` for a body missing the required `"text"` field or with `text` longer than **10,000 characters**, and HTTP `413` for request bodies over 1 MB (rejected before parsing). The length limits exist because normalization is CPU-bound — they keep one oversized request from stalling the worker for every other caller.

### Endpoint: `POST /api/v1/{lang}/normalize`

Normalizes a given string of text for the specified language.

**Path Parameters:**
-   `lang` (string, required): The two-letter language code (ISO 639-1) for the normalization rules to apply, case-insensitive. Example: `sr`.

**Request Body:**
```json
{
  "text": "Tekst za normalizaciju, napisan 25.12.2023. godine, košta €1.234,56."
}
```

**Example cURL Request:**
```bash
curl -X 'POST' \
  'http://localhost:8000/api/v1/sr/normalize' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "text": "Sastanak je 25.12.2023. godine. Cena je 1.500 RSD."
}' | jq
```

**Example Success Response (200 OK):**
```json
{
  "normalized_text": "Sastanak je dvadeset petog decembra dve hiljade dvadeset treće godine. Cena je hiljadu petsto dinara.",
  "applied": true,
  "detail": null
}
```

**Behavior for an unsupported language (e.g., `zh`):**
The request still succeeds. The original text is returned unchanged (HTTP 200) with `applied: false`, and a warning is logged server-side — see [Non-Blocking Contract](#non-blocking-contract):
```json
{
  "normalized_text": "Sastanak je 25.12.2023. godine. Cena je 1.500 RSD.",
  "applied": false,
  "detail": "Language 'zh' is not supported; text returned unchanged."
}
```

### Endpoint: `GET /api/v1/languages`

Returns the sorted list of language codes that have a registered normalizer.

**Example Response (200 OK):**
```json
{
  "languages": ["ca", "de", "el", "en", "es", "fr", "hr", "hu", "it", "mt", "ne", "pl", "pt", "ru", "sl", "sr"]
}
```

### Endpoint: `GET /health`

Liveness probe, also used by the Docker `HEALTHCHECK`.

**Example Response (200 OK):**
```json
{
  "status": "ok"
}
```

---

## Getting Started (Local Development)

### Prerequisites

-   Python 3.10+
-   [Poetry](https://python-poetry.org/docs/#installation) for dependency management.
-   [Docker](https://www.docker.com/get-started) (for containerized workflow).

### Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/bgajic25/tts-text-normalizer.git
    cd tts-text-normalizer
    ```

2.  **Install dependencies using Poetry:**
    This command will create a virtual environment (`.venv`) and install all necessary packages from `pyproject.toml`.
    ```bash
    poetry install
    ```

### Running the Service

-   **Run the FastAPI server with hot-reload:**
    ```bash
    poetry run uvicorn app.main:app --reload
    ```
    The API will be available at `http://localhost:8000`.

### Using it directly from Python

The normalizers do not require the web service — strategies are registered at import time, so you can embed them in any Python program:

```python
import app.normalizers  # registers all language strategies
from app.normalizers.factory import normalizer_factory

sr = normalizer_factory.get_strategy("sr")
print(sr.normalize("Sastanak je 25.12.2023. godine. Cena je 1.500 RSD."))
# → "Sastanak je dvadeset petog decembra dve hiljade dvadeset treće godine. Cena je hiljadu petsto dinara."
```

---

## Testing

Run the full test suite with:

```bash
poetry run python -m pytest tests/ -v
```

### Golden Files

Per-language expected outputs live in `tests/goldens/<lang>.json` — one file per supported language (e.g. `tests/goldens/sr.json`). Each golden file maps input strings to their expected normalized output, locking that language's end-to-end behavior: any change that alters a language's output fails its golden test, so intentional behavior changes must update the corresponding golden file alongside the code.

## Continuous Integration

GitHub Actions (`.github/workflows/ci.yml`) runs `ruff`, `mypy`, and the `pytest` suite on every push to `main` and on every pull request.

---

## Containerization (Docker)

This service is designed to be run as a container. The `Dockerfile` is a multi-stage build based on `python:3.10-slim-bookworm`:

-   The **builder stage** installs only the runtime dependencies (`poetry install --only main`) into an in-project virtualenv.
-   The **final stage** copies just the virtualenv and application code — the production image contains no Poetry and no dev dependencies — and runs as a non-root `appuser`.
-   A `HEALTHCHECK` probes `GET /health` (30s interval, 5s timeout, 10s start period, 3 retries), so `docker inspect --format='{{.State.Health.Status}}'` and orchestrators see the container's real health.

### Building the Image

Build a production-ready Docker image using the provided multi-stage `Dockerfile`.

```bash
docker build -t tts-text-normalizer:1.2.0 .
```

### Running the Container

-   **Run in Production Mode:**
    This runs the container in detached mode from the lean, production-ready image.
    ```bash
    docker run -d --name tts-normalizer-api -p 8000:8000 tts-text-normalizer:1.2.0
    ```

-   **Run in Development Mode (with Hot-Reload):**
    This command mounts your local `app` directory into the container, allowing `uvicorn` to automatically reload on code changes.
    ```bash
    docker run -d --name tts-normalizer-dev \
      -p 8000:8000 \
      -v "$(pwd)/app:/app/app" \
      tts-text-normalizer:1.2.0 \
      uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ```

-   **To view logs:** `docker logs -f tts-normalizer-api`
-   **To stop the container:** `docker stop tts-normalizer-api`

---

## How to Add a New Language

New languages are added by **subclassing the shared bases** in `app/normalizers/common/` — you write data files, a handful of thin subclasses, and the language-specific parts (date formats, grammar quirks). The full hook reference lives in [`app/normalizers/common/README.md`](app/normalizers/common/README.md); English (`app/normalizers/en/`) is the reference implementation to copy.

1.  **Create the Module Directory:**
    Create a new directory inside `app/normalizers/` for the new language.
    ```
    app/normalizers/xx/
    ├── __init__.py
    ├── data/
    │   ├── months.json
    │   ├── currencies.json
    │   ├── measurements.json
    │   └── dictionary.json
    ├── rules/
    │   ├── __init__.py
    │   ├── base_handler.py           (language base: _lang, _data_path, decimal_word)
    │   ├── date_handler.py            (mostly language-specific)
    │   ├── range_handler.py           (thin subclass of BaseRangeHandler)
    │   ├── sign_handler.py            (thin subclass of BaseSignHandler)
    │   ├── currency_handler.py        (thin subclass of BaseCurrencyHandler)
    │   ├── measurement_handler.py     (thin subclass of BaseMeasurementHandler)
    │   ├── multiplication_handler.py  (thin subclass of BaseMultiplicationHandler)
    │   ├── number_handler.py          (thin subclass of BaseNumberHandler)
    │   ├── dictionary_handler.py      (thin subclass of BaseDictionaryHandler)
    │   └── year_handler.py            (only for languages with year case inflection)
    └── strategy.py                    (ChainNormalizerStrategy: a `handlers` tuple)
    ```

2.  **Add Data Files:**
    Place language-specific data (month names, currency info, measurement units, dictionary entries) as JSON files in the `data/` directory.

    > **Dictionary case-sensitivity convention:** keys in `dictionary.json` that are all-lowercase match case-insensitively (e.g. `"kafa"` also matches `Kafa` and `KAFA`), while keys containing at least one uppercase letter match exactly (e.g. `"Wi-Fi"` matches only `Wi-Fi`).

3.  **Create the Language Base Handler:**
    In `rules/base_handler.py`, subclass `LanguageBaseHandler` and set `_lang`, `_data_path`, and `decimal_word` as **class attributes** (not in `__init__` — see the docstring in `app/normalizers/common/base_handler.py` for why). If num2words does not support the language, override `_to_cardinal` here with a custom converter (see `el`, `mt`, `ne`).

4.  **Implement Rule Handlers as Thin Subclasses:**
    Each concrete handler inherits from the language base **first**, then the common base, e.g. `class XxNumberHandler(XxBaseHandler, BaseNumberHandler)`. Most need only class attributes (`times_word`, `conjunction`) or nothing at all; override the documented hooks for grammar-specific behavior.

5.  **Declare the Language Strategy:**
    In `strategy.py`, subclass `ChainNormalizerStrategy` and list the handler classes in a `handlers` tuple — instantiation and linking are automatic. `TextPreCleanHandler` **must be first** and `TTSCleanupHandler` **must be last** (see [Handler Chain](#handler-chain) for the order in between).

6.  **Register the New Strategy — in three places:**
    Missing any one of these breaks the test suite at collection:
    -   `app/normalizers/__init__.py` — the runtime factory (registration happens at import time; no application startup hook is required),
    -   `STRATEGIES` in `tests/test_goldens.py`,
    -   `STRATEGIES` in `tests/test_grammar_corpus.py`.

    (`tests/test_api.py` needs no edit — it derives the language list from the packages on disk.)

7.  **Add the Test Files:**
    -   `tests/goldens/xx.json` — representative input/expected-output pairs locking end-to-end behavior (`tests/test_goldens.py`).
    -   `tests/grammar/xx.json` and `tests/grammar/backlog/xx.json` — the shared corpus. Every one of the canonical case IDs (`CANONICAL_IDS` in `tests/test_grammar_corpus.py`) must appear in exactly one of the two files: correct outputs in the first, known-wrong ones in the backlog with `current`/`correct`/`note`. `tests/test_corpus_complete` enforces the coverage and `tests/test_backlog_accuracy.py` keeps the backlog honest.

## Code Quality

This project uses `Ruff` for linting/formatting and `Mypy` for static type checking.

-   **Run Ruff:** `poetry run ruff check .`
-   **Run Mypy:** `poetry run mypy app`

## Contributing

Contributions are very welcome — especially **new languages**! The architecture is designed so a language can be added as a self-contained module without touching core code. See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow, the add-a-language checklist, and the golden-file policy.

## License

This project is licensed under the [MIT License](LICENSE).
