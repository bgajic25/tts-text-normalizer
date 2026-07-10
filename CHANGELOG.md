# Change Log

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/)
and this project adheres to [Semantic Versioning](http://semver.org/).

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
