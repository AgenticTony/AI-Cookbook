"""Simple rate limiting middleware."""

import asyncio
import logging
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Awaitable, Callable

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class ClientState:
    """Rate limit state per client."""

    request_count: int = 0
    window_start: float = field(default_factory=time.time)
    blocked_until: float = 0.0


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple in-memory rate limiting middleware."""

    def __init__(self, app) -> None:
        """Initialize middleware."""
        super().__init__(app)
        self.settings = get_settings()
        self._clients: defaultdict[str, ClientState] = defaultdict(ClientState)
        self._lock = asyncio.Lock()

    def _get_client_id(self, request: Request) -> str:
        """Extract client identifier."""
        # Try API key first, fall back to IP
        api_key = request.headers.get(self.settings.api_key_header)
        if api_key:
            return f"key:{api_key[:8]}"
        return f"ip:{request.client.host if request.client else 'unknown'}"

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Process request with rate limiting."""
        if request.url.path in ["/health", "/metrics"]:
            # Skip rate limiting for health endpoint
            return await call_next(request)

        client_id = self._get_client_id(request)
        now = time.time()

        async with self._lock:
            client = self._clients[client_id]

            # Check if blocked
            if client.blocked_until > now:
                retry_after = int(client.blocked_until - now)
                logger.warning(f"Rate limit exceeded for {client_id}")
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={"error": "Rate limit exceeded", "retry_after": retry_after},
                    headers={"Retry-After": str(retry_after)},
                )

            # Slide the window
            window_elapsed = now - client.window_start
            if window_elapsed >= 60.0:
                client.request_count = 0
                client.window_start = now

            # Check limit
            client.request_count += 1
            if client.request_count > self.settings.rate_limit_per_minute:
                # Block for 60 seconds
                client.blocked_until = now + 60.0
                client.request_count = 0
                logger.warning(f"Rate limit hit for {client_id}, blocking for 60s")

        response = await call_next(request)
        return response
