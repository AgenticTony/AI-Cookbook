# 🤖 AI-Cookbook

> **Production-ready skill files for Claude Code** — Transform Claude Code into an AI Engineering powerhouse.

Drop these structured markdown files into any project and Claude Code gains deep expertise in building AI/LLM applications. No configuration needed.

## ⭐ What's Inside

### 🧩 Skills (4 production-ready knowledge files)

| Skill | Description | Size |
|-------|-------------|------|
| **[AI-ENGINEER](skills/AI-ENGINEER.md)** | Core AI engineering — LLM integration, RAG basics, agents, prompts, API design, cost, safety | ~25KB |
| **[RAG-ARCHITECT](skills/RAG-ARCHITECT.md)** | Deep RAG expertise — chunking, embeddings, vector stores, hybrid search, re-ranking, evaluation | ~25KB |
| **[AGENT-BUILDER](skills/AGENT-BUILDER.md)** | Multi-agent systems — architectures, tool design, memory, guardrails, debugging, production | ~23KB |
| **[PROMPT-ENGINEER](skills/PROMPT-ENGINEER.md)** | Prompt mastery — CoT, few-shot, system prompt design, injection defense, optimization | ~14KB |
| **[AI-SAFETY](skills/AI-SAFETY.md)** | Security & responsibility — PII handling, input/output validation, guardrails, compliance | ~14KB |

### ⌨️ Commands (4 Claude Code slash commands)

| Command | Description |
|---------|-------------|
| `/ai-architect` | Generate a full AI system architecture from a description |
| `/rag-setup` | Design a complete RAG pipeline with implementation code |
| `/agent-design` | Design a multi-agent system with tools, memory, and guardrails |
| `/prompt-review` | Analyze a prompt and provide specific improvements |

### 📁 Templates (2 starter project templates)

| Template | Stack |
|----------|-------|
| **[Python AI Service](templates/python-ai-service/)** | FastAPI + OpenAI + PostgreSQL |
| **[.NET AI Service](templates/dotnet-ai-service/)** | ASP.NET Core + Azure OpenAI + PostgreSQL |

## 🚀 Quick Start

### Option 1: Full Kit
```bash
git clone https://github.com/AgenticTony/AI-Cookbook.git

# Copy everything to your project
cp -r AI-Cookbook/skills/ your-project/.claude/skills/
cp -r AI-Cookbook/commands/ your-project/.claude/commands/
```

### Option 2: Individual Skill
```bash
# Just grab the AI engineer skill
curl -O https://raw.githubusercontent.com/AgenticTony/AI-Cookbook/main/skills/AI-ENGINEER.md

# Reference it in your CLAUDE.md:
echo "See AI-ENGINEER.md for AI engineering patterns" >> .claude/CLAUDE.md
```

Then just use Claude Code normally — it'll automatically read the skill files.

## 💡 Why AI-Cookbook?

Building AI applications is hard. Getting Claude Code to produce **consistent, production-quality** AI code is harder. Most developers end up with:

- ❌ Fragile RAG pipelines that retrieve garbage
- ❌ Agents that loop forever or hallucinate tools
- ❌ Prompts that work once and fail on edge cases
- ❌ No evaluation or testing strategy
- ❌ Security holes (PII leaks, prompt injection)

AI-Cookbook encodes **battle-tested patterns** from real AI engineering into structured knowledge files that Claude Code can use reliably.

## 📊 What's Covered

### AI-ENGINEER
- Model selection guide (which model for which task)
- API call patterns with retry and error handling
- When to use frameworks vs raw API calls
- AI API design with FastAPI
- Evaluation framework
- Cost optimization strategies
- Stack recommendations

### RAG-ARCHITECT
- Complete RAG pipeline (8 stages)
- Document ingestion and pre-processing
- 8 chunking strategies with decision matrix
- Embedding model comparison (7 models)
- Vector store comparison (8 stores) with pgvector setup
- Query transformation (4 strategies)
- Hybrid search implementation
- Re-ranking with Cohere
- Evaluation framework (retrieval + answer quality)

### AGENT-BUILDER
- 4 architecture patterns (router, tool-using, supervisor, parallel)
- Tool design do's and don'ts
- Memory systems (ephemeral, session, long-term, working)
- Complete guardrail system
- Common failure modes and debugging
- Production checklist

### PROMPT-ENGINEER
- System prompt anatomy
- 7 prompt patterns with examples
- Few-shot learning rules
- Output format enforcement
- Prompt optimization and A/B testing
- Prompt injection defense
- Token optimization

### AI-SAFETY
- Input sanitization pipeline
- Output validation system
- Content moderation
- API key management
- RAG context sanitization (indirect injection defense)
- Responsible AI guidelines
- Security checklist

## 🤝 Contributing

Contributions welcome! This is an open project. If you have patterns that work well, submit a PR.

## 📄 License

MIT — Use it however you want.

---

**Built with ❤️ by [@AgenticTony](https://github.com/AgenticTony)**
