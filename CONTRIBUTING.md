# Contributing

Thanks for your interest in improving tts-text-normalizer! Contributions of all kinds are welcome — the most valuable one is **adding a new language**, but bug reports, grammar fixes, new test cases and documentation improvements are all appreciated.

## Development setup

Requirements: Python 3.10+ and [Poetry](https://python-poetry.org/docs/#installation).

```bash
git clone https://github.com/bgajic25/tts-text-normalizer.git
cd tts-text-normalizer
poetry install
```

Before opening a pull request, make sure all three of these pass:

```bash
poetry run ruff check app tests   # lint
poetry run mypy app               # type check
poetry run python -m pytest tests/ -v
```

CI runs the same three commands on every pull request.

## Adding a new language

This is the contribution the architecture was designed for. A language is a self-contained package under `app/normalizers/<lang>/` — JSON data files plus thin subclasses of the shared bases in `app/normalizers/common/`. No core code needs to change.

Follow the step-by-step guide in the [README](README.md#how-to-add-a-new-language) and the hook reference in [`app/normalizers/common/README.md`](app/normalizers/common/README.md). In short:

1. Copy the structure of an existing language — `app/normalizers/en/` is the simplest reference; pick a grammatically closer one if your language has case inflection (`pl`), gender agreement (`es`), or needs a custom number converter (`el`, `mt`, `ne`).
2. Add the JSON data files (`months.json`, `currencies.json`, `measurements.json`, `dictionary.json`).
3. Implement the handlers as thin subclasses — including `range_handler.py` and `sign_handler.py`, whose `minus_word`/`from_word`/`to_word` hooks are required (a language that omits the sign handler silently speaks negative values as positive) — and declare the chain in `strategy.py`: subclass `ChainNormalizerStrategy` and list the handler classes in the `handlers` tuple (`TextPreCleanHandler` first, `TTSCleanupHandler` last) — no wiring code needed.
4. Register the strategy in **three** places — missing any one of them breaks the test suite at collection:
   - `app/normalizers/__init__.py` (the runtime factory),
   - `STRATEGIES` in `tests/test_goldens.py`,
   - `STRATEGIES` in `tests/test_grammar_corpus.py`.
   (`tests/test_api.py` needs no edit — it derives the list from the packages on disk.)
5. **Add tests** — this is required for a language PR to be merged:
   - `tests/goldens/<lang>.json` — representative input/expected pairs locking end-to-end behavior, including at least one messy input (emoji/URL/markdown) and one decimal case.
   - `tests/grammar/<lang>.json` — the shared grammar corpus (same case IDs as every other language; see `CANONICAL_IDS` in `tests/test_grammar_corpus.py` for the list). Cases your normalizer does not yet handle correctly go to `tests/grammar/backlog/<lang>.json` with a `current`/`correct`/`note` entry instead — known limitations are documented, not hidden.

A native or fluent speaker should verify the expected outputs. If you are not one, say so in the PR so we can look for a reviewer.

## Fixing grammar in an existing language

`tests/grammar/backlog/<lang>.json` is the list of known-wrong outputs — each entry documents the current output, the correct one, and a note about the cause. Fixing a backlog case means: implement the fix, move the case from the backlog file into `tests/grammar/<lang>.json`, and update any affected goldens. This is enforced: `tests/test_backlog_accuracy.py` fails when a backlog `current` no longer matches real output (stale) or when it equals `correct` (fixed but not moved).

## Golden-file policy

Golden files (`tests/goldens/*.json`) lock each language's output. If your change intentionally alters output, update the golden files in the same PR and explain the change in the PR description. A golden diff with no explanation will be treated as a regression.

## Pull request guidelines

- Keep PRs focused: one language, one bug fix, or one feature per PR.
- All CI checks (ruff, mypy, pytest) must pass.
- Follow the existing code style — the codebase is fully typed and lint-clean; keep it that way.

## Reporting bugs

Open a GitHub issue with the language code, the input text, the output you got, and the output you expected. Normalization bugs are usually easy to fix once they are reproducible as a one-line test case.
