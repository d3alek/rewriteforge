"""Pydantic models for request/response validation."""

from enum import Enum

from pydantic import BaseModel, Field, field_validator


class RewriteStyle(str, Enum):
    """Supported rewriting styles."""

    PIRATE = "pirate"
    HAIKU = "haiku"
    FORMAL = "formal"


class RewriteRequest(BaseModel):
    """Request model for text rewriting."""

    text: str = Field(..., min_length=1, max_length=5000)
    style: RewriteStyle = Field(default=RewriteStyle.FORMAL)

    @field_validator("text")
    @classmethod
    def validate_text_length(cls, v: str) -> str:
        """Validate text length."""
        if len(v) > 5000:
            raise ValueError("Text must not exceed 5000 characters")
        if not v.strip():
            raise ValueError("Text cannot be empty")
        return v


class RewriteResponse(BaseModel):
    """Response model for text rewriting."""

    original: str
    rewritten: str
    style: str
    cached: bool


class HealthResponse(BaseModel):
    """Response model for health check."""

    status: str


class MetricsResponse(BaseModel):
    """Response model for metrics."""

    rewrite_requests_total: int
    cache_hits_total: int
    cache_misses_total: int
    llm_calls_total: int
