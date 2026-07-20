from typing import Literal
from pydantic import BaseModel, Field
from app.config import settings


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=settings.max_text_length)
    lang: Literal["english", "yoruba", "hausa", "igbo"] = "english"
    speaker: str | None = Field(
        None,
        description="Speaker name. Leave null for a random voice matching the language.",
    )
    temperature: float = Field(settings.default_temperature, ge=0.0, le=1.0)
    repetition_penalty: float = Field(settings.default_repetition_penalty, ge=1.0, le=2.0)
    max_length: int = Field(settings.default_max_length, ge=100, le=8000)


class JobSubmittedResponse(BaseModel):
    job_id: str
    status: Literal["queued"] = "queued"


class JobStatusResponse(BaseModel):
    job_id: str
    status: Literal["queued", "processing", "completed", "failed"]
    audio_url: str | None = Field(
        None, description="Populated when status is 'completed'."
    )
    error: str | None = Field(None, description="Populated when status is 'failed'.")
    created_at: float
    updated_at: float


class SpeakersResponse(BaseModel):
    english: list[str]
    yoruba: list[str]
    hausa: list[str]
    igbo: list[str]


class HealthResponse(BaseModel):
    status: Literal["ok", "loading", "error"]
    model_loaded: bool
    queue_depth: int
