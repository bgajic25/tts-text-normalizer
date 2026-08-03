FROM python:3.10-slim-bookworm AS builder

WORKDIR /app

ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=true

RUN pip install poetry

COPY pyproject.toml poetry.lock ./

RUN poetry install --only main --no-root

COPY ./app ./app



FROM python:3.10-slim-bookworm AS final

WORKDIR /app

RUN groupadd -r appuser && useradd -r -g appuser appuser

# The venv must be on PATH: without it only the absolute-path CMD
# below works, and any override naming a venv entry point (the
# documented hot-reload dev command) fails with exit 127.
ENV PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

COPY --from=builder /app/.venv ./.venv

COPY --from=builder /app/app ./app

RUN chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3).status==200 else 1)"]

CMD ["/app/.venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
