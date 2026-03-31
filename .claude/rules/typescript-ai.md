---
paths:
  - "**/*.ts"
  - "**/*.tsx"
---

# TypeScript AI Engineering Rules

When building AI applications in TypeScript/Node.js:

## SDK Usage (Anthropic Primary)
```ts
// Vercel AI SDK v6 with Anthropic (recommended)
import { anthropic, streamText, generateText } from '@ai-sdk/anthropic'
import { createOpenAICompatible } from '@ai-sdk/openai-compatible'

const result = streamText({
  model: anthropic('claude-sonnet-4-6'),
  prompt: 'Explain quantum computing',
  temperature: 0.7,
  maxTokens: 1024
})
```

```ts
// Direct Anthropic SDK
import Anthropic from '@anthropic-ai/sdk'

const client = new Anthropic() // Reads ANTHROPIC_API_KEY env var
const response = await client.messages.create({
  model: 'claude-sonnet-4-6',
  max_tokens: 1024,
  messages: [{ role: 'user', content: 'Hello' }]
})
```

## Model Selection
- `anthropic('claude-sonnet-4-6')` — Default, balanced speed/quality
- `anthropic('claude-haiku-4-5')` — Fast/cheap (classification, routing)
- `anthropic('claude-opus-4-6')` — Complex reasoning (research, analysis)

## OpenAI as Alternative
```ts
import { openai } from '@ai-sdk/openai'

const result = streamText({
  model: openai('gpt-4o'),
  prompt: 'Explain quantum computing'
})
```

## Streaming
- Use `streamText()` from Vercel AI SDK for streaming responses
- Always handle stream errors (network disconnect, model timeout)
- Use `toTextStreamResponse()` for text-only or `toUIMessageStreamResponse()` for chat UIs
- Test both streaming and non-streaming paths

```ts
import { anthropic, streamText } from '@ai-sdk/anthropic'

export async function POST(req: Request) {
  const { messages } = await req.json()
  const result = streamText({
    model: anthropic('claude-sonnet-4-6'),
    messages
  })
  return result.toTextStreamResponse()
}
```

## API Routes (Next.js)
- Use Route Handlers (`app/api/*/route.ts`) for AI endpoints
- Return `toTextStreamResponse()` or `toUIMessageStreamResponse()` for streaming
- Implement rate limiting with `@upstash/ratelimit` or similar
- Always validate request body with zod schemas

## API Routes (Express/Fastify)
- Use `express` or `fastify` for standalone AI APIs
- Use `zod` middleware for input validation
- Implement proper error middleware (catch AI SDK errors, map to HTTP status)
- Use `pino` for structured logging

## Error Handling
```ts
import { APIError } from '@anthropic-ai/sdk'

try {
  const response = await client.messages.create(...)
} catch (error) {
  if (error instanceof APIError) {
    if (error.status === 429) {
      // Rate limit - exponential backoff
    } else if (error.status >= 500) {
      // Server error - fallback to cheaper model
    }
  }
}
```

## Cost Tracking
- Track `usage.prompt_tokens` and `usage.completion_tokens` from every response
- Log model, tokens, and latency for every request
- Use `langfuse` or `helicone` for production cost/quality monitoring

## Structured Output (AI SDK v6)
```ts
import { anthropic, generateText } from '@ai-sdk/anthropic'
import { Output } from 'ai-sdk/output'

const { output } = await generateText({
  model: anthropic('claude-sonnet-4-6'),
  output: Output.object({
    schema: z.object({
      name: z.string(),
      score: z.number()
    })
  }),
  prompt: 'Extract name and score from...'
})
```

## React Hook (DefaultChatTransport)
```ts
import { useChat } from '@ai-sdk/react'
import { anthropic } from '@ai-sdk/anthropic'

const { messages, input, sendMessage, isLoading } = useChat({
  api: '/api/chat',
  transport: {
    type: 'default'
  }
})

// Send message: sendMessage({ text: input })
```

## Project Structure
```
src/
├── app/api/           # API routes
├── lib/
│   ├── ai/            # AI client setup, prompts, tools
│   │   ├── client.ts  # Anthropic client singleton
│   │   ├── prompts.ts # Prompt templates
│   │   └── tools.ts   # Function/tool definitions
│   ├── db/            # Database queries
│   └── utils/         # Shared utilities
├── components/         # React components
└── types/             # TypeScript types/interfaces
```

See @docs/AI-ENGINEER.md for model selection, prompt patterns, and API design.
