---
paths:
  - "**/*.tsx"
  - "**/components/**"
---

# React AI Integration Rules

When building AI-powered user interfaces with React/Next.js:

## AI Chat UI Patterns
- Use `useChat()` from Vercel AI SDK v6 for chat interfaces
- Use `useCompletion()` for text generation (not chat)
- Always show loading states during streaming
- Handle stream errors gracefully (show retry button, not crash)
- Auto-scroll to bottom on new messages
- Show typing indicator while streaming

## Streaming Implementation (AI SDK v6)
```tsx
// Next.js App Router + Vercel AI SDK v6
import { useChat } from '@ai-sdk/react'

export function Chat() {
  const { messages, input, sendMessage, status, setInput } = useChat({
    api: '/api/chat',
    transport: { type: 'default' }
  })

  const isLoading = status === 'streaming' || status === 'submitted'

  return (
    <div>
      {messages.map(m => (
        <div key={m.id}>{m.role === 'user' ? 'You: ' : 'AI: '}{m.content}</div>
      ))}
      <form onSubmit={(e) => { e.preventDefault(); sendMessage({ text: input }) }}>
        <input value={input} onChange={e => setInput(e.target.value)} disabled={isLoading} />
      </form>
    </div>
  )
}
```

## Structured Output Display
- Parse JSON from AI responses with `zod` validation
- Handle parsing errors (fallback to raw text)
- Render structured data with dedicated components, not raw JSON
- Show confidence scores when available

## UX Best Practices
- Show character count or token estimate for long inputs
- Provide "stop generating" button during streaming
- Cache previous responses (localStorage or server-side)
- Support message editing and regeneration
- Show AI model name and latency in debug mode

## Performance
- Use `React.memo` on message components (re-render only when content changes)
- Debounce auto-save (typing indicators, draft messages)
- Virtualize long conversation lists (react-window/react-virtuoso)
- Lazy-load heavy AI components with `React.lazy()`

## Error States
- Show user-friendly errors for: network failure, rate limiting, model overload
- Implement retry with exponential backoff on the client
- Distinguish between "AI thinking" (loading) and "AI failed" (error)
- Never show raw error messages or stack traces

## Accessibility
- Use `role="log"` on chat containers (screen readers announce new messages)
- Use `aria-live="polite"` for AI responses
- Support keyboard navigation (Enter to send, Shift+Enter for newline)
- Ensure color contrast meets WCAG AA
