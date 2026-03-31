---
paths:
  - "**/*.py"
  - "**/*.pyi"
---

# Python AI Engineering Rules

When writing Python code for AI/ML applications, follow these conventions:

## Structure
- Use `async/await` for all I/O-bound operations (LLM calls, API requests, database queries)
- Organize into modules: `client.py` (LLM calls), `prompts.py` (templates), `models.py` (Pydantic schemas), `config.py` (settings)
- Use `pydantic-settings` for configuration (not raw `os.environ`)

## LLM Client (Anthropic Primary)
```python
from anthropic import Anthropic

client = Anthropic()  # Reads ANTHROPIC_API_KEY env var

# Async with httpx
import httpx
async_client = Anthropic(http_client=httpx.AsyncClient())

response = await async_client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": prompt}]
)
```

## OpenAI as Alternative
```python
from openai import AsyncOpenAI

client = AsyncOpenAI()  # Reads OPENAI_API_KEY env var
response = await client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": prompt}]
)
```

## Error Handling
- Never let an LLM API call crash the application — always wrap in try/except
- Implement retry with exponential backoff for transient errors (429, 500, 503)
- Return structured error responses, not stack traces
- Log errors with context (model, tokens, latency) but never log API keys or PII

```python
from anthropic import RateLimitError, APITimeoutError, APIError
import tenacity

@tenacity.retry(
    retry=tenacity.retry_if_exception_type(RateLimitError),
    wait=tenacity.wait_exponential(multiplier=1, max=60),
    stop=tenacity.stop_after_attempt(3)
)
async def call_clude(messages: list) -> str:
    try:
        response = await client.messages.create(...)
        return response.content[0].text
    except (APITimeoutError, APIError) as e:
        logger.error(f"LLM error: {e}")
        raise
```

## API Design
- Use FastAPI with Pydantic v2 models for request/response
- Validate all inputs with `Field` constraints (min_length, max_length, ge, le)
- Return structured JSON responses with metadata (model, tokens, cost, latency)
- Include a `/health` endpoint

```python
from pydantic import BaseModel, Field
from fastapi import FastAPI

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)

class ChatResponse(BaseModel):
    content: str
    model: str
    tokens: int

@app.post("/chat")
async def chat(req: ChatRequest) -> ChatResponse:
    response = await client.messages.create(...)
    return ChatResponse(
        content=response.content[0].text,
        model=response.model,
        tokens=response.usage.input_tokens + response.usage.output_tokens
    )
```

## Cost Tracking
- Track token usage from every response (`usage.input_tokens`, `usage.output_tokens`)
- Log model, tokens, and latency for every request
- Use `langfuse` or `helicone` for production cost/quality monitoring

## Security
- API keys in environment variables only (never hardcoded)
- Sanitize all LLM inputs before processing (see @docs/AI-SAFETY.md)
- Validate all LLM outputs before returning to users
- Never log raw user input or LLM output to persistent storage

See @docs/AI-ENGINEER.md for complete patterns and @docs/AI-SAFETY.md for security details.
