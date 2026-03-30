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

## Error Handling
- Never let an LLM API call crash the application — always wrap in try/except
- Implement retry with exponential backoff for transient errors (429, 500, 503)
- Return structured error responses, not stack traces
- Log errors with context (model, tokens, latency) but never log API keys or PII

## LLM Integration
- Use `httpx.AsyncClient` for API calls (not `requests` — it's sync)
- Always set explicit timeouts (default 60s for LLM calls)
- Track token usage and cost per request
- Choose the cheapest model that meets quality requirements

## API Design
- Use FastAPI with Pydantic v2 models for request/response
- Validate all inputs with `Field` constraints (min_length, max_length, ge, le)
- Return structured JSON responses with metadata (model, tokens, cost, latency)
- Include a `/health` endpoint

## Security
- API keys in environment variables only (never hardcoded)
- Sanitize all LLM inputs before processing (see @docs/AI-SAFETY.md)
- Validate all LLM outputs before returning to users
- Never log raw user input or LLM output to persistent storage

See @docs/AI-ENGINEER.md for complete patterns and @docs/AI-SAFETY.md for security details.
