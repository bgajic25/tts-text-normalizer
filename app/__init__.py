#: Single source of truth for the service version. `tests/test_api.py`
#: asserts it matches pyproject.toml, so the two cannot drift (the
#: Docker image installs dependencies with --no-root, so package
#: metadata is not available at runtime to read it from).
__version__ = "1.2.0"
