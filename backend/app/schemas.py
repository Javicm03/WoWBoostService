from typing import Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[dict[str, str]] = Field(default_factory=list, max_length=20)
    session_id: str | None = Field(default=None, max_length=100)
    email_consent: Literal["accepted", "declined"] | None = None


class ChatResponse(BaseModel):
    reply: str
    sources: list[str] = Field(default_factory=list)
    draft_created: bool = False
    email_consent_required: bool = False
    email_summary_sent: bool = False
    session_id: str


class HealthResponse(BaseModel):
    status: str
    model_configured: bool
    observability_enabled: bool


class BoosterContactRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=6, max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    service: str = Field(min_length=2, max_length=80)
    details: str = Field(default="", max_length=1200)
    booster: Literal["Insanity", "Uthred", "Knario", "Padre Grombel", "January"] = "Insanity"
    data_sharing_consent: bool


class BoosterContactResponse(BaseModel):
    message: str
