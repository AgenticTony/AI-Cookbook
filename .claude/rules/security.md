---
paths:
  - "**/*"
---

# AI Security Rules

These rules apply to ALL files in the project:

## Input Security
- Sanitize all user input before passing to LLMs (strip injection patterns)
- Wrap user input in delimiters to prevent prompt injection
- Validate and truncate input length (max 4000 chars by default)
- Remove zero-width characters and invisible Unicode

## Output Security
- Validate LLM output before returning to users
- Check for PII (emails, phone numbers, SSN, credit cards) in output
- Check for code injection (script tags, eval, exec) in output
- Mask or remove any detected PII

## Secret Management
- API keys in environment variables only (never in code)
- `.env` files must be in `.gitignore`
- Use different keys for dev/staging/production
- Set spending limits on all LLM API keys
- Never log API keys, even partially

## RAG Security
- Sanitize retrieved context before passing to LLM (indirect injection defense)
- Log and flag documents with detected injection patterns
- Don't silently drop suspicious chunks — log the event

## General
- All AI endpoints require authentication
- Rate limit per user and per API key
- Log all AI interactions (without PII or raw content)
- Implement a kill switch to disable AI features immediately

See @docs/AI-SAFETY.md for complete implementation patterns and code examples.
