import logging

from fastapi import APIRouter, Path

from app.core.exceptions import LanguageNotSupportedError
from app.normalizers.factory import normalizer_factory
from app.schemas.normalization import (
    LanguagesResponse,
    NormalizationRequest,
    NormalizationResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/languages",
    response_model=LanguagesResponse,
    summary="List supported languages",
)
def list_languages():
    """Returns the sorted list of language codes with a registered normalizer."""
    return LanguagesResponse(languages=normalizer_factory.supported_languages)


@router.post(
    "/{lang}/normalize",
    response_model=NormalizationResponse,
    summary="Normalize text for a specific language",
)
def normalize_text(
    request: NormalizationRequest,
    lang: str = Path(
        ...,
        min_length=2,
        max_length=2,
        pattern="^[a-zA-Z]{2}$",
        examples=["sr"],
        description="Two-letter language code (ISO 639-1), case-insensitive."
    ),
):
    """
    Normalizes the provided text according to the rules for the specified language.

    This endpoint never fails on well-formed input: on any error
    (unsupported language, handler crash, bad data files) it logs the
    problem and returns the original text unchanged, so callers' pipelines
    are never blocked. Degraded responses are marked with
    ``applied: false`` plus a ``detail`` so callers can detect them.
    """
    try:
        strategy = normalizer_factory.get_strategy(lang.lower())
        normalized_text = strategy.normalize(request.text)
        return NormalizationResponse(normalized_text=normalized_text)
    except LanguageNotSupportedError:
        logger.warning(
            "Unsupported language '%s' requested; returning text unchanged.", lang
        )
        return NormalizationResponse(
            normalized_text=request.text,
            applied=False,
            detail=f"Language '{lang}' is not supported; text returned unchanged.",
        )
    except Exception as e:
        logger.error("Normalization failed for lang=%s: %s", lang, e, exc_info=True)
        return NormalizationResponse(
            normalized_text=request.text,
            applied=False,
            detail="Normalization failed internally; text returned unchanged.",
        )
