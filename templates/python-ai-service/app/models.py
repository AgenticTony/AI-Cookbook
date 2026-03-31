"""Pydantic v2 models for requests and responses."""

from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Message(BaseModel):
    """Chat message."""

    role: Literal["user", "assistant"]
    content: str

    @field_validator("content")
    @classmethod
    def sanitize_content(cls, v: str) -> str:
        """Sanitize input to prevent injection."""
        # Remove zero-width characters and limit length
        sanitized = "".join(c for c in v if ord(c) >= 32 or c in "\n\r\t")
        return sanitized[:4000]


class ChatRequest(BaseModel):
    """Chat completion request."""

    messages: list[Message] = Field(min_items=1, max_items=50)
    model: str | None = None
    max_tokens: int | None = Field(None, ge=1, le=16000)
    temperature: float | None = Field(None, ge=0.0, le=1.0)
    stream: bool = False

    @field_validator("messages")
    @classmethod
    def validate_messages(cls, v: list[Message]) -> list[Message]:
        """Ensure messages alternate properly."""
        if not v:
            raise ValueError("At least one message required")
        if v[0].role != "user":
            raise ValueError("First message must be from user")
        for i in range(1, len(v)):
            if v[i].role == v[i - 1].role:
                raise ValueError(f"Messages must alternate; duplicate {v[i].role} at position {i}")
        return v


class Usage(BaseModel):
    """Token usage information."""

    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost_usd: float


class ChatResponse(BaseModel):
    """Chat completion response."""

    id: str = Field(default_factory=lambda: f"chat_{datetime.now(UTC).strftime('%Y%m%d%H%M%S%f')}")
    model: str
    content: str
    finish_reason: Literal["end_turn", "max_tokens", "stop_sequence"]
    usage: Usage


class ErrorResponse(BaseModel):
    """Error response."""

    error: str
    detail: str | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


class HealthResponse(BaseModel):
    """Health check response."""

    status: Literal["healthy", "unhealthy"]
    service: str
    version: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
