# Next.js AI Chatbot Template

A production-ready AI chatbot built with Next.js 15, AI SDK v6, and Claude.

## Features

- Streaming responses from Claude
- Clean, minimal UI with Tailwind CSS
- Stop generation support
- Error handling and loading states
- Edge runtime for optimal performance

## Quick Start

```bash
# 1. Copy this template
cp -r templates/nextjs-ai-chatbot/ my-chatbot/

# 2. Install dependencies
cd my-chatbot
npm install

# 3. Configure environment
cp .env.example .env
# Edit .env with your Anthropic API key

# 4. Run development server
npm run dev

# 5. Open http://localhost:3000
```

## Project Structure

```
nextjs-ai-chatbot/
├── app/
│   ├── layout.tsx              # Root layout with metadata
│   ├── page.tsx                # Home page rendering Chat component
│   ├── api/
│   │   └── chat/
│   │       └── route.ts        # Streaming chat endpoint (Edge runtime)
│   └── globals.css             # Tailwind base + custom styles
├── components/
│   ├── chat.tsx                # Chat UI using useChat from @ai-sdk/react
│   ├── message.tsx             # Message bubble component
│   └── chat-input.tsx          # Input with send + stop buttons
├── lib/
│   └── ai/
│       └── prompts.ts          # System prompt templates
├── package.json
├── tailwind.config.ts
├── tsconfig.json
├── .env.example
└── README.md
```

## Environment Variables

```env
# .env
ANTHROPIC_API_KEY=your_api_key_here
```

## Deployment

```bash
# Deploy to Vercel
npx vercel

# Or push to GitHub with Vercel connected
git push origin main
```

## Tech Stack

- **Next.js 15** - React framework with App Router
- **AI SDK v6** - Unified AI SDK for streaming
- **@ai-sdk/anthropic** - Anthropic provider
- **@ai-sdk/react** - React hooks (`useChat`)
- **Tailwind CSS** - Styling
- **TypeScript** - Type safety

## Model Used

Claude Sonnet 4.6 (`claude-sonnet-4.6`) - Balanced performance and speed.
