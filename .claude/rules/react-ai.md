---
paths:
  - "**/*.tsx"
  - "**/components/**"
---

# React AI Integration Rules

When building AI-powered user interfaces with React/Next.js:

## AI Chat UI Patterns
- Use `useChat()` from Vercel AI SDK for chat interfaces
- Use `useCompletion()` for text generation (not chat)
- Always show loading states during streaming
- Handle stream errors gracefully (show retry button, not crash)
- Auto-scroll to bottom on new messages
- Show typing indicator while streaming

## Streaming Implementation
```tsx
// Next.js App Router + Vercel AI SDK
import { useChat } from 'ai/react'

export function Chat() {
  const { messages, input, handleInputChange, handleSubmit, isLoading } = useChat()
  return (
    <div>
      {messages.map(m => (
        <div key={m.id}>{m.role === 'user' ? 'You: ' : 'AI: '}{m.content}</div>
      ))}
      <form onSubmit={handleSubmit}>
        <input value={input} onChange={handleInputChange} disabled={isLoading} />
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
