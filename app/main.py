import logging
import time
import uuid

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import RequestResponseEndpoint
from starlette.types import ASGIApp, Message, Receive, Scope, Send

# Importing the package registers all normalizer strategies at import time.
from app import normalizers  # noqa: F401
from app.api.v1 import api_router
from app.core.config import settings
from app.normalizers.factory import normalizer_factory

# Make application logs actually reach stderr under uvicorn/gunicorn, which
# configure only their own loggers and leave the root logger without
# handlers (so app warnings/errors would otherwise be silently dropped).
# basicConfig is a no-op when the root logger is already configured (tests,
# embedding applications), so external logging setups are respected.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

logger = logging.getLogger(__name__)
logger.info(
    "Normalizer strategies registered: %s",
    ", ".join(normalizer_factory.supported_languages),
)

#: Reject oversized bodies before JSON parsing. The schema's max_length on
#: `text` bounds accepted input, but only after the body has been parsed;
#: this guard keeps a multi-megabyte payload from being parsed at all.
MAX_BODY_BYTES = 1_000_000


class _BodyTooLarge(Exception):
    pass


class BodySizeLimitMiddleware:
    """Rejects request bodies over ``max_body_bytes`` with HTTP 413.

    Pure ASGI middleware that BOTH checks the Content-Length header up
    front AND counts the bytes actually received, so a chunked request
    (no Content-Length) cannot bypass the limit: it is aborted as soon
    as the received size exceeds the cap, before the body is parsed.
    """

    def __init__(self, app: ASGIApp, max_body_bytes: int) -> None:
        self.app = app
        self.max_body_bytes = max_body_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers") or [])
        declared = headers.get(b"content-length")
        try:
            declared_too_large = (
                declared is not None and int(declared) > self.max_body_bytes
            )
        except ValueError:
            declared_too_large = False  # malformed header; framework rejects it
        if declared_too_large:
            await self._reject(scope, receive, send)
            return

        received = 0
        too_large = False
        response_started = False

        async def counting_receive() -> Message:
            nonlocal received, too_large
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > self.max_body_bytes:
                    too_large = True
                    raise _BodyTooLarge()
            return message

        async def guarded_send(message: Message) -> None:
            nonlocal response_started
            # Once the limit trips, suppress whatever error response the
            # framework produces for the aborted body read (FastAPI turns
            # it into a 400) — unless a real response already started —
            # so the 413 below is the one the client sees.
            if too_large and not response_started:
                return
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, counting_receive, guarded_send)
        except _BodyTooLarge:
            pass
        if too_large and not response_started:
            await self._reject(scope, receive, send)

    @staticmethod
    async def _reject(scope: Scope, receive: Receive, send: Send) -> None:
        response = JSONResponse(
            status_code=413, content={"detail": "Request body too large."}
        )
        await response(scope, receive, send)


app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION)
app.add_middleware(BodySizeLimitMiddleware, max_body_bytes=MAX_BODY_BYTES)


@app.middleware("http")
async def request_context(
    request: Request, call_next: RequestResponseEndpoint
) -> Response:
    """Per-request observability: a request ID (honoring an incoming
    X-Request-ID) echoed in the response, and one access-log line with
    method, path, status and duration — enough to trace a slow or degraded
    normalization call without extra infrastructure."""
    request_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:16]
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "%s %s -> %s in %.1fms rid=%s",
        request.method,
        request.url.path,
        response.status_code,
        (time.perf_counter() - start) * 1000,
        request_id,
    )
    return response


app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/")
def read_root():
    return {"message": f"Welcome to the {settings.APP_NAME}"}


@app.get("/health")
def health():
    return {"status": "ok"}
