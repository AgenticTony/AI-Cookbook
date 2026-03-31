"""Anthropic Claude client with retry and fallback."""

import logging
from typing import Literal

import anthropic
from anthropic import Anthropic, APIConnectionError, APIStatusError, APITimeoutError
from anthropic.types import Message as AnthropicMessage

from app.config import get_settings
from app.llm.cost import CostTracker, estimate_tokens
from app.models import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

# Cost per million tokens (USD, as of 2025)
PRICING = {
    "claude-sonnet-4-6": {"input": 3.0, "output": 15.0},
    "claude-haiku-4-5": {"input": 0.80, "output": 4.0},
}


class AnthropicClient:
    """Anthropic Claude client with automatic retry and fallback."""

    def __init__(self) -> None:
        """Initialize the client."""
        settings = get_settings()
        self._sync_client = Anthropic(api_key=settings.anthropic_api_key)
        self._async_client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self.cost_tracker = CostTracker()
        self.default_model = settings.default_model
        self.fallback_model = settings.fallback_model

    def _create_messages(
        self, request: ChatRequest
    ) -> list[anthropic.types.MessageParam]:
        """Convert ChatRequest messages to Anthropic format."""
        messages: list[anthropic.types.MessageParam] = []
        for msg in request.messages:
            if msg.role == "user":
                messages.append({"role": "user", "content": msg.content})
            else:
                messages.append({"role": "assistant", "content": msg.content})
        return messages

    def _calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """Calculate cost in USD."""
        pricing = PRICING.get(model, PRICING["claude-haiku-4-5"])
        input_cost = (input_tokens / 1_000_000) * pricing["input"]
        output_cost = (output_tokens / 1_000_000) * pricing["output"]
        return input_cost + output_cost

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """Send chat request with retry and fallback."""
        settings = get_settings()
        model = request.model or self.default_model
        max_tokens = request.max_tokens or settings.max_tokens
        temperature = request.temperature or settings.temperature

        # Estimate cost before request
        estimated_input = estimate_tokens(str(request.messages))
        estimated_cost = self._calculate_cost(model, estimated_input, max_tokens)

        if estimated_cost > settings.max_cost_per_request_usd:
            raise ValueError(
                f"Estimated cost ${estimated_cost:.4f} exceeds limit "
                f"${settings.max_cost_per_request_usd:.4f}"
            )

        messages = self._create_messages(request)

        # Try primary model with fallback
        models_to_try = [model]
        if model != self.fallback_model:
            models_to_try.append(self.fallback_model)

        last_error = None

        for attempt_model in models_to_try:
            for attempt in range(3):  # 3 retries per model
                try:
                    response: AnthropicMessage = await self._async_client.messages.create(
                        model=attempt_model,
                        messages=messages,
                        max_tokens=max_tokens,
                        temperature=temperature,
                    )

                    usage = ChatResponse.Usage(
                        input_tokens=response.usage.input_tokens,
                        output_tokens=response.usage.output_tokens,
                        total_tokens=response.usage.input_tokens + response.usage.output_tokens,
                        estimated_cost_usd=self._calculate_cost(
                            attempt_model,
                            response.usage.input_tokens,
                            response.usage.output_tokens,
                        ),
                    )

                    self.cost_tracker.track(usage.total_tokens, usage.estimated_cost_usd)

                    return ChatResponse(
                        model=attempt_model,
                        content=response.content[0].text,
                        finish_reason=response.stop_reason,
                        usage=usage,
                    )

                except APIStatusError as e:
                    last_error = e
                    if e.status_code == 429:  # Rate limit
                        logger.warning(f"Rate limited, attempt {attempt + 1}/3")
                        await asyncio_sleep(2 ** attempt)
                    elif e.status_code >= 500:  # Server error
                        logger.warning(f"Server error {e.status_code}, attempt {attempt + 1}/3")
                        await asyncio_sleep(1)
                    else:
                        # Client error, don't retry
                        raise

                except (APIConnectionError, APITimeoutError) as e:
                    last_error = e
                    logger.warning(f"Connection error, attempt {attempt + 1}/3")
                    await asyncio_sleep(2 ** attempt)

            # Switch to fallback model if primary failed
            if attempt_model != models_to_try[-1]:
                logger.warning(f"Primary model {attempt_model} failed, trying fallback")

        raise RuntimeError(f"All retries exhausted. Last error: {last_error}")


# Helper for async sleep without importing at top level
async def asyncio_sleep(seconds: float) -> None:
    """Async sleep helper."""
    import asyncio

    await asyncio.sleep(seconds)
