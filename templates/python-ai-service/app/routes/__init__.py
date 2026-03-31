"""API routes."""

from app.routes.chat import chat_completion
from app.routes.health import health_check

__all__ = ["chat_completion", "health_check"]
