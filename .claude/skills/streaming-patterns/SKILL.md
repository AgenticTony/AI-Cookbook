---
name: streaming-patterns
description: Implements streaming patterns for AI applications including SSE, tool call streams, partial JSON, and real-time updates. Use when building chat interfaces, streaming APIs, real-time AI responses, or handling incremental LLM output.
---

# Streaming Patterns

Implements streaming patterns for AI applications.

## Trigger Phrases

- "stream llm response"
- "real-time ai output"
- "sse streaming"
- "incremental response"
- "stream to frontend"

## Vercel AI SDK v6: streamText

The canonical pattern for streaming to React components:

```typescript
import { streamText } from 'ai';
import { anthropic } from '@ai-sdk/anthropic';
import { toUIMessageStreamResponse } from 'ai/react';

export async function POST(req: Request) {
  const { messages } = await req.json();

  const result = await streamText({
    model: anthropic('claude-sonnet-4.6'),
    messages,
  });

  // v6 pattern: use toUIMessageStreamResponse
  return toUIMessageStreamResponse(result.stream);
}
```

**Frontend with useChat**:
```typescript
import { useChat } from '@ai-sdk/react';

const { messages, input, handleSubmit } = useChat({
  api: '/api/chat',
});

// Streaming happens automatically
// Note: In v6, handleSubmit remains for forms, or use sendMessage({ text })
```

**Note**: In v6, `toDataStreamResponse` was replaced by `toUIMessageStreamResponse`.

## Anthropic Streaming

Direct API usage for fine-grained control:

```python
from anthropic import Anthropic
import json

client = Anthropic()

def stream_response(prompt: str):
    with client.messages.stream(
        model="claude-sonnet-4.6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    ) as stream:
        for event in stream:
            if event.type == "text_delta":
                yield f"data: {json.dumps({'type': 'token', 'text': event.delta.text})}\n\n"
            elif event.type == "content_block_stop":
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
```

## SSE Format Specification

Server-Sent Events format:

```
data: {"type": "token", "text": "Hello"}

data: {"type": "token", "text": " world"}

data: {"type": "done"}

```

**Rules**:
- Each message: `data: <json>\n\n`
- One blank line after each data line
- Use `event:` for named events (optional)
- Use `id:` for client reconnection (optional)

## Streaming Tool Calls

Tool calls stream as they're invoked:

```python
for event in stream:
    if event.type == "content_block_start":
        if event.content_block.type == "tool_use":
            tool_name = event.content_block.name
            yield f"data: {{'type': 'tool_start', 'name': '{tool_name}'}}\n\n"
    elif event.type == "input_json_delta":
        # Streaming tool input arguments
        yield f"data: {{'type': 'tool_delta', 'delta': {event.delta}}}\n\n"
```

## Handling Errors Mid-Stream

```python
def safe_stream(generator):
    try:
        for chunk in generator:
            yield chunk
    except Exception as e:
        # Send error event to client
        yield f"data: {{'type': 'error', 'message': '{str(e)}'}}\n\n"
    finally:
        yield f"data: {{'type': 'done'}}\n\n"
```

**Client disconnect handling**:
```python
from contextlib import contextmanager

@contextmanager
def handle_disconnect():
    try:
        yield
    except GeneratorExit:
        # Client disconnected
        logger.info("Client disconnected during stream")
        raise
```

## Backpressure Handling

For slow clients, buffer strategically:

```python
import asyncio
from fastapi import Response

async def stream_with_backpressure(generator, buffer_size=10):
    queue = asyncio.Queue(maxsize=buffer_size)

    async def producer():
        async for item in generator:
            await queue.put(item)

    async def consumer():
        while True:
            item = await queue.get()
            if item is None:
                break
            yield item

    # Run producer and consumer concurrently
    asyncio.create_task(producer())
    async for item in consumer():
        yield item
```

## Streaming Reasoning

For extended thinking models:

```python
for event in stream:
    if event.type == "thinking_delta":
        # Reasoning content (not shown to user by default)
        yield f"data: {{'type': 'reasoning', 'text': '{event.delta.text}'}}\n\n"
    elif event.type == "text_delta":
        # Final response
        yield f"data: {{'type': 'content', 'text': '{event.delta.text}'}}\n\n"
```

## Partial JSON Streaming

For structured output that streams:

```python
import jsonpartial

buffer = ""
for chunk in stream:
    buffer += chunk
    try:
        # Try to parse what we have so far
        partial = jsonpartial.loads(buffer)
        yield f"data: {{'type': 'partial', 'data': {json.dumps(partial)}}}\n\n"
    except json.JSONDecodeError:
        continue  # Not valid JSON yet, keep buffering
```

## Quick Reference

| Pattern | Complexity | Best For |
|---------|------------|----------|
| AI SDK streamText | Low | React apps, UI streaming |
| Anthropic stream() | Medium | Backend services, fine control |
| SSE | Low | Browser compatibility |
| WebSocket | High | Bidirectional, low latency |
| gRPC streaming | High | Internal services, performance |

## Common Pitfalls

| Issue | Solution |
|-------|----------|
| Mixed newlines | Always use `\n\n` after SSE data |
| CORS errors | Add `Access-Control-Allow-Origin: *` |
| Buffer bloat | Implement backpressure handling |
| Orphaned connections | Set reasonable timeouts, handle disconnects |

## References

- @docs/AI-ENGINEER.md — API design patterns
- Vercel AI SDK docs: https://sdk.vercel.ai/docs
- Anthropic API docs: https://docs.anthropic.com/
