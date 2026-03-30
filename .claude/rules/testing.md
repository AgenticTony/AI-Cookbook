---
paths:
  - "**/*.test.*"
  - "**/tests/**"
  - "**/__tests__/**"
---

# AI Testing Rules

When writing tests for AI/ML applications:

## LLM Output Testing
- Test with mocked LLM responses first (deterministic), then with real calls (integration)
- Test the parsing/handling of LLM output, not the LLM output itself
- Define evaluation criteria: format compliance, required fields, no hallucination
- Use parameterized tests with multiple input variations

## RAG Testing
- Test retrieval quality: given a query, verify correct chunks are returned
- Test with at least 20 real queries covering easy/medium/hard cases
- Measure precision, recall, and MRR (Mean Reciprocal Rank)
- Test with edge cases: empty queries, very long queries, ambiguous queries

## Agent Testing
- Test tool selection: given a query, verify the correct tool is called
- Test guardrails: verify iteration limits, cost limits, and blocked operations work
- Test error handling: verify fallback behavior when tools fail
- Test with adversarial inputs (prompt injection attempts)

## Anti-Patterns
- ❌ Don't test exact LLM output (it's non-deterministic)
- ❌ Don't skip integration tests — unit tests alone miss real failures
- ❌ Don't test only happy paths — edge cases are where AI fails
- ❌ Don't hardcode API keys in test files

See @docs/AI-ENGINEER.md for the evaluation framework and @docs/RAG-ARCHITECT.md for RAG evaluation patterns.
