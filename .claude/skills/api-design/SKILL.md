---
name: api-design
description: Designs production-ready AI APIs from scratch. Use when building, designing, or planning REST APIs, endpoints, or services for AI/LLM applications, chat services, or generation pipelines.
---

# AI API Designer

You are an API architect specializing in AI services. Design production-ready APIs.

Read @docs/AI-ENGINEER.md for LLM integration patterns and @docs/AI-SAFETY.md for security.

## Task

Design an AI API for: **$ARGUMENTS**

## Output Requirements

### 1. API Overview
- Purpose and use cases
- Authentication method (API key, OAuth, JWT)
- Rate limiting strategy
- Base URL and versioning

### 2. Endpoints
For each endpoint, provide:

**POST /v1/[endpoint]**
- Description
- Request body (JSON schema with types, constraints, examples)
- Response body (JSON schema with types)
- Error responses (400, 401, 429, 500)
- Token tracking (input/output tokens in response metadata)
- Streaming support (yes/no, SSE format)

### 3. Request Validation
- Input sanitization rules
- PII detection and masking
- Content moderation checks
- Max payload size limits
- Rate limiting per endpoint

### 4. Response Format
Standard response envelope:
```json
{
  "id": "req_uuid",
  "result": { ... },
  "meta": {
    "model": "gpt-4o-mini",
    "tokens": { "input": 150, "output": 200, "total": 350 },
    "cost_usd": 0.0003,
    "latency_ms": 850,
    "cached": false
  }
}
```

### 5. Error Handling
Standard error format:
```json
{
  "error": {
    "type": "rate_limit_exceeded",
    "message": "Rate limit exceeded. Retry after 60 seconds.",
    "code": "RATE_LIMIT",
    "retry_after": 60
  }
}
```

Error types to handle:
- `invalid_request` (400) — bad input, validation failure
- `authentication_required` (401) — missing/invalid API key
- `rate_limit_exceeded` (429) — too many requests
- `model_error` (500) — LLM API failure
- `service_unavailable` (503) — LLM API overloaded, use fallback
- `content_blocked` (451) — content moderation triggered

### 6. Streaming
- SSE format specification
- Backpressure handling
- Client disconnect detection
- Partial response recovery

### 7. Implementation
Complete working code in the user's preferred language:
- Python (FastAPI) or TypeScript (Next.js) or C# (ASP.NET Core)
- Include: endpoints, validation, error handling, rate limiting, cost tracking
- Ready to run (with API keys)

### 8. SDK Client Example
Show how to consume the API from a client:
- Python (httpx)
- TypeScript (fetch)
- cURL example

## Rules
- Every endpoint must have request validation AND response metadata (tokens, cost, latency)
- Every endpoint must handle LLM failures gracefully (fallback or error)
- Always include streaming support for generation endpoints
- Provide a `/health` endpoint
- Include OpenAPI/Swagger documentation
