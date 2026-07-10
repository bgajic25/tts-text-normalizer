import logging

from fastapi import FastAPI

# Importing the package registers all normalizer strategies at import time.
from app import normalizers  # noqa: F401
from app.api.v1 import api_router
from app.core.config import settings
from app.normalizers.factory import normalizer_factory

logger = logging.getLogger(__name__)
logger.info(
    "Normalizer strategies registered: %s",
    ", ".join(normalizer_factory.supported_languages),
)

app = FastAPI(title=settings.APP_NAME)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/")
def read_root():
    return {"message": f"Welcome to the {settings.APP_NAME}"}


@app.get("/health")
def health():
    return {"status": "ok"}
