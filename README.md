# 🤖 AI-Cookbook

> **Production-ready skill files for Claude Code** — Transform Claude Code into an AI Engineering powerhouse.

Drop these structured markdown files into any project and Claude Code gains deep expertise in building AI/LLM applications. No configuration needed.

## What's Inside

### 🧩 Skills
Pre-built knowledge files that give Claude Code expert-level understanding of AI engineering patterns.

| Skill | Description | Status |
|-------|-------------|--------|
| **AI-ENGINEER** | Core AI engineering patterns — RAG, agents, LLM integration, prompt engineering | ✅ v1.0 |
| **RAG-ARCHITECT** | Vector DB selection, chunking strategies, retrieval optimization, hybrid search | 🚧 Coming Soon |
| **AGENT-BUILDER** | Multi-agent systems, tool-use patterns, orchestration, memory management | 🚧 Coming Soon |
| **PROMPT-ENGINEER** | Prompt patterns, chain-of-thought, few-shot, system prompt design | 🚧 Coming Soon |
| **AI-SAFETY** | Guardrails, output filtering, PII handling, responsible AI practices | 🚧 Coming Soon |

### ⌨️ Commands
Slash commands for common AI engineering workflows.

| Command | Description |
|---------|-------------|
| `/ai-architect` | Generate a full AI system architecture from requirements |
| `/rag-setup` | Set up a RAG pipeline with optimal chunking and retrieval |
| `/agent-design` | Design a multi-agent system with tool integration |
| `/prompt-review` | Analyze and improve prompts for reliability and cost |
| `/ai-audit` | Audit an AI project for best practices and anti-patterns |

### 📁 Templates
Starter configurations for common AI project types.

| Template | Stack |
|----------|-------|
| `python-ai-service` | FastAPI + OpenAI + PostgreSQL |
| `rag-app` | LangChain + ChromaDB + Streamlit |
| `agent-system` | LangGraph + OpenAI Agents SDK |
| `ai-api` | FastAPI + Azure OpenAI + Docker |

## Quick Start

### Claude Code (recommended)
```bash
# Clone the repo
git clone https://github.com/AgenticTony/AI-Cookbook.git

# Copy skills to your project
cp -r AI-Cookbook/skills/ your-project/.claude/skills/
cp -r AI-Cookbook/commands/ your-project/.claude/commands/
```

Then just use Claude Code normally — it'll automatically read the skill files and apply the patterns.

### Manual
Each skill file is a standalone markdown file. You can:
- Reference it directly in your CLAUDE.md: `See skills/AI-ENGINEER.md for AI patterns`
- Copy sections into your existing project CLAUDE.md
- Use it as a reference guide while prompting

## Why AI-Cookbook?

Building AI applications is hard. Getting Claude Code to produce **consistent, production-quality** AI code is harder. Most developers end up with:
- Fragile RAG pipelines that retrieve garbage
- Agents that loop forever or hallucinate tools
- Prompts that work once and fail on edge cases
- No evaluation or testing strategy

AI-Cookbook encodes battle-tested patterns from real AI engineering into structured knowledge files that Claude Code can use reliably.

## Contributing

Contributions welcome! This is an open project. If you have patterns that work well, submit a PR.

## License

MIT — Use it however you want.

---

**Built by [@AgenticTony](https://github.com/AgenticTony)**
