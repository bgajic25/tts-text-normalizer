from pydantic import BaseModel, Field


class NormalizationRequest(BaseModel):
    text: str = Field(
        ...,
        examples=[
            "Tekst za normalizaciju, napisan 25.12.2023. godine, "
            "košta €1.234,56."
        ],
        description=(
            "The input string to be normalized. "
            "Empty text is returned unchanged."
        ),
    )


class NormalizationResponse(BaseModel):
    normalized_text: str = Field(
        ...,
        examples=[
            "Tekst za normalizaciju, napisan dvadeset petog decembra "
            "dve hiljade dvadeset treće. godine, košta hiljadu dvesta "
            "trideset četiri evra i pedeset šest centi."
        ],
        description="The resulting normalized string.",
    )


class LanguagesResponse(BaseModel):
    languages: list[str] = Field(
        ...,
        examples=[["de", "en", "sr"]],
        description="Sorted list of supported two-letter language codes."
    )
