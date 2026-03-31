---
paths:
  - "**/*.py"
  - "**/*.ts"
  - "**/*.tsx"
  - "**/*.js"
---

# Anthropic AI SDK Rules

When using Anthropic Claude models via the official SDKs:

## Python SDK
```python
from anthropic import Anthropic

client = Anthropic()  # Reads ANTHROPIC_API_KEY env var

# Basic usage
response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello"}]
)

# Streaming
with client.messages.stream(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Explain async"}]
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
```

## TypeScript SDK
```ts
import Anthropic from '@anthropic-ai/sdk'

const client = new Anthropic() // Reads ANTHROPIC_API_KEY env var

// Basic usage
const response = await client.messages.create({
  model: 'claude-sonnet-4-6',
  max_tokens: 1024,
  messages: [{ role: 'user', content: 'Hello' }]
})

// Streaming
const stream = await client.messages.stream({
  model: 'claude-sonnet-4-6',
  max_tokens: 1024,
  messages: [{ role: 'user', content: 'Explain async' }]
})
for await (const text of stream.textStream) {
  process.stdout.write(text)
}
```

## Vercel AI SDK
```ts
import { anthropic, streamText } from 'ai-sdk/anthropic' // or '@ai-sdk/anthropic'

const result = streamText({
  model: anthropic('claude-sonnet-4-6'),
  prompt: 'Explain quantum computing'
})
```

## Model Selection
- `claude-sonnet-4-6` — Default, balanced speed/quality (most tasks)
- `claude-haiku-4-5` — Fast/cheap (simple classification, routing)
- `claude-opus-4-6` — Complex reasoning (research, analysis)

## Structured Output
```python
# Request XML-tagged output for parsing
response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Output result in <data> tags"}]
)
# Parse with: re.search(r'<data>(.*?)</data>', response.content[0].text, re.DOTALL)
```

## Extended Thinking
```python
response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Solve this step by step"}],
    betas=["extended-thinking-2024-08-28"],  # Enable thinking
    extra_body={"thinking": {"budget_tokens": 8000, "type": "enabled"}}  # Budget for thinking
)
```

## Tool Use / Function Calling
```python
response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    tools=[{
        "name": "get_weather",
        "description": "Get weather for a location",
        "input_schema": {
            "type": "object",
            "properties": {"location": {"type": "string"}},
            "required": ["location"]
        }
    }],
    messages=[{"role": "user", "content": "What's the weather in Seattle?"}]
)
# Check response.stop_reason === "tool_use" for tool calls
```

## Prompt Caching
```python
response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    system=[{
        "type": "text",
        "text": "Long system prompt...",
        "cache_control": {"type": "ephemeral"}  # Cache this block
    }],
    messages=[{"role": "user", "content": "Question"}]
)
# Cached content: 50% price discount on reads
```

## Batch API
```python
# Process multiple requests efficiently
from anthropic import Anthropic

client = Anthropic()
batch = client.messages.batch.create(
    requests=[
        {"custom_id": "1", "params": {"model": "claude-sonnet-4-6", "max_tokens": 1024, "messages": [...]}}
    ]
)
```

## Error Handling
```python
from anthropic import Anthropic, APITimeoutError, APIError, RateLimitError

try:
    response = client.messages.create(...)
except RateLimitError:
    time.sleep(60)  # Backoff
except APITimeoutError:
    # Retry with longer timeout
except APIError as e:
    log.error(f"Anthropic API error: {e}")
```

## OpenAI as Alternative
```python
# For comparison or fallback
from openai import OpenAI
client = OpenAI()
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Hello"}]
)
```

See @docs/AI-ENGINEER.md for model selection and cost optimization.
