from pydantic import BaseModel, Field

#: Upper bound on the input text length. Normalization is CPU-bound regex
#: work; unbounded input would let a single request stall the worker (and
#: its /health endpoint). TTS pipelines send sentences or paragraphs, so
#: this is generous. Longer inputs get a standard 422 validation error.
MAX_TEXT_LENGTH = 10_000


class NormalizationRequest(BaseModel):
    text: str = Field(
        ...,
        max_length=MAX_TEXT_LENGTH,
        examples=[
            "Tekst za normalizaciju, napisan 25.12.2023. godine, "
            "košta €1.234,56."
        ],
        description=(
            "The input string to be normalized. "
            "Empty text is returned unchanged. "
            f"Maximum length: {MAX_TEXT_LENGTH} characters."
        ),
    )


class NormalizationResponse(BaseModel):
    normalized_text: str = Field(
        ...,
        examples=[
            "Tekst za normalizaciju, napisan dvadeset petog decembra "
            "dve hiljade dvadeset treće godine, košta hiljadu dvesta "
            "trideset četiri evra i pedeset šest centi."
        ],
        description="The resulting normalized string.",
    )
    applied: bool = Field(
        default=True,
        description=(
            "True if normalization ran; False if the text was returned "
            "unchanged (unsupported language or internal error). Lets "
            "callers detect silent degradation instead of treating every "
            "200 as a successful normalization."
        ),
    )
    detail: str | None = Field(
        default=None,
        description="Why normalization was skipped, when `applied` is false.",
    )


class LanguagesResponse(BaseModel):
    languages: list[str] = Field(
        ...,
        examples=[["de", "en", "sr"]],
        description="Sorted list of supported two-letter language codes."
    )
