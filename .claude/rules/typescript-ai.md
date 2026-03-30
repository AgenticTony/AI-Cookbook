---
paths:
  - "**/*.ts"
  - "**/*.tsx"
---

# TypeScript AI Engineering Rules

When building AI applications in TypeScript/Node.js:

## SDK Usage
- Use `openai` SDK v4+ (default exports, not `new OpenAI()`)
- Use `@anthropic-ai/sdk` for Claude models
- Use `ai` (Vercel AI SDK) for streaming, tool calling, and multi-provider support
- Always set `maxTokens` and `temperature` explicitly
- Use `zod` schemas for structured output validation

## Streaming
- Use `streamText()` from Vercel AI SDK for streaming responses
- Always handle stream errors (network disconnect, model timeout)
- Use `StreamingTextResponse` or `toDataStreamResponse()` for API routes
- Test both streaming and non-streaming paths

## API Routes (Next.js)
- Use Route Handlers (`app/api/*/route.ts`) for AI endpoints
- Return `StreamingTextResponse` for streaming, `NextResponse.json()` for non-streaming
- Implement rate limiting with `@upstash/ratelimit` or similar
- Always validate request body with zod schemas

## API Routes (Express/Fastify)
- Use `express` or `fastify` for standalone AI APIs
- Use `zod` middleware for input validation
- Implement proper error middleware (catch AI SDK errors, map to HTTP status)
- Use `pino` for structured logging

## Error Handling
- Catch `APIError` from OpenAI SDK and `APIStatusError` from Anthropic SDK
- Handle 429 (rate limit) with exponential backoff + retry
- Handle 500/503 (server error) with fallback to cheaper model
- Never expose raw error objects to clients
- Implement circuit breaker for external AI service calls

## Cost Tracking
- Track `usage.prompt_tokens` and `usage.completion_tokens` from every response
- Log model, tokens, and latency for every request
- Use `langfuse` or `helicone` for production cost/quality monitoring

## Project Structure
```
src/
├── app/api/           # API routes
├── lib/
│   ├── ai/            # AI client setup, prompts, tools
│   │   ├── client.ts  # OpenAI/Anthropic client singleton
│   │   ├── prompts.ts # Prompt templates
│   │   └── tools.ts   # Function/tool definitions
│   ├── db/            # Database queries
│   └── utils/         # Shared utilities
├── components/         # React components
└── types/             # TypeScript types/interfaces
```

See @docs/AI-ENGINEER.md for model selection, prompt patterns, and API design.
