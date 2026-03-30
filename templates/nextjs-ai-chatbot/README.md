# Next.js AI Chatbot Template

> Next.js 14 + Vercel AI SDK + OpenAI — Production-ready streaming chatbot.

## Stack

- **Framework:** Next.js 14 (App Router)
- **AI:** Vercel AI SDK (`ai` package) + OpenAI
- **Styling:** Tailwind CSS
- **Deployment:** Vercel (recommended)

## Quick Start

```bash
# 1. Copy this template
cp -r templates/nextjs-ai-chatbot/ my-chatbot/

# 2. Install dependencies
cd my-chatbot
npm install

# 3. Configure environment
cp .env.example .env.local
# Edit .env.local with your OpenAI API key

# 4. Run development server
npm run dev

# 5. Open http://localhost:3000
```

## Project Structure

```
nextjs-ai-chatbot/
├── app/
│   ├── layout.tsx              # Root layout with providers
│   ├── page.tsx                # Home page
│   ├── api/
│   │   └── chat/
│   │       └── route.ts        # Streaming chat endpoint
│   └── globals.css             # Tailwind globals
├── components/
│   ├── Chat.tsx                # Main chat component
│   ├── Message.tsx             # Individual message component
│   ├── ChatInput.tsx           # Input with send/stop buttons
│   └── StreamingMessage.tsx    # Streaming text with cursor
├── lib/
│   ├── ai/
│   │   ├── client.ts           # AI client setup
│   │   └── prompts.ts          # System prompts
│   └── utils.ts                # Shared utilities
├── types/
│   └── index.ts                # TypeScript types
├── package.json
├── tailwind.config.ts
├── tsconfig.json
├── .env.example
└── README.md
```

## Key Implementation

### Streaming Chat Endpoint

```typescript
// app/api/chat/route.ts
import { openai } from "@ai-sdk/openai";
import { streamText } from "ai";

export const maxDuration = 30; // Vercel function timeout

export async function POST(req: Request) {
  const { messages } = await req.json();

  const result = streamText({
    model: openai("gpt-4o-mini"),
    system: `You are a helpful AI assistant. Be concise and accurate.
    
If you don't know something, say so clearly. Don't fabricate information.
Use markdown formatting for code blocks and lists.`,
    messages,
    temperature: 0.7,
    maxTokens: 1000,
  });

  return result.toDataStreamResponse();
}
```

### Chat Component

```typescript
// components/Chat.tsx
"use client";
import { useChat } from "ai/react";
import { Message } from "./Message";
import { ChatInput } from "./ChatInput";

export function Chat() {
  const { messages, input, handleInputChange, handleSubmit, isLoading, stop } = useChat({
    api: "/api/chat",
  });

  return (
    <div className="flex flex-col h-screen max-w-2xl mx-auto">
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 mt-20">
            <p className="text-2xl font-semibold">AI Chatbot</p>
            <p>Ask me anything</p>
          </div>
        )}
        {messages.map((message) => (
          <Message key={message.id} message={message} />
        ))}
        {isLoading && (
          <div className="text-gray-400 animate-pulse">Thinking...</div>
        )}
      </div>
      <ChatInput
        input={input}
        onChange={handleInputChange}
        onSubmit={handleSubmit}
        isLoading={isLoading}
        onStop={stop}
      />
    </div>
  );
}
```

### Message Component

```typescript
// components/Message.tsx
import { type Message as AIMessage } from "ai";

export function Message({ message }: { message: AIMessage }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[80%] rounded-lg px-4 py-2 ${
          isUser
            ? "bg-blue-600 text-white"
            : "bg-gray-100 text-gray-900 dark:bg-gray-800 dark:text-gray-100"
        }`}
      >
        <div className="whitespace-pre-wrap">{message.content}</div>
      </div>
    </div>
  );
}
```

## Environment Variables

```env
# .env.local
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

## Deployment

```bash
# Deploy to Vercel
npx vercel

# Or push to GitHub with Vercel connected
git push origin main
```
