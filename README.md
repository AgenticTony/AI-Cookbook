# 🤖 AI-Cookbook

> **Production-ready skills and rules for Claude Code** — Expert AI engineering knowledge that loads automatically.

Drop this into any Claude Code project and instantly gain deep expertise in building AI/LLM applications.

## ⚡ Quick Start

```bash
git clone https://github.com/AgenticTony/AI-Cookbook.git
cd your-project

# Copy the entire .claude/ directory
cp -r AI-Cookbook/.claude/ .claude/

# Copy knowledge docs (referenced by skills via @imports)
cp -r AI-Cookbook/docs/ docs/
```

Now just use Claude Code normally — the skills and rules load automatically.

## 🧩 Skills (Slash Commands)

Invoke with `/command-name` or Claude auto-loads them when relevant:

| Command | Description |
|---------|-------------|
| `/ai-architect` | Generate a full AI system architecture from a description |
| `/rag-setup` | Design a complete RAG pipeline with working implementation |
| `/agent-design` | Design a multi-agent system with tools, memory, and guardrails |
| `/prompt-review` | Analyze and improve a prompt with scoring and cost analysis |

## 📏 Rules (Auto-Loaded by File Type)

Rules in `.claude/rules/` load automatically when working with matching files:

| Rule File | Triggers On | What It Provides |
|-----------|-------------|-----------------|
| `python-ai.md` | `**/*.py` | Python AI conventions, async patterns, error handling, FastAPI best practices |
| `dotnet-ai.md` | `**/*.cs` | C#/.NET AI conventions, Azure OpenAI patterns, DI, error handling |
| `testing.md` | `**/*.test.*`, `**/tests/**` | AI testing strategies — mock LLM responses, RAG eval, agent testing |
| `security.md` | All files | Input sanitization, output validation, PII handling, secret management |

## 📚 Knowledge Docs

Deep reference material loaded on-demand via `@imports`:

| Doc | Content |
|-----|---------|
| **AI-ENGINEER.md** (~25KB) | Model selection, LLM integration patterns, API design, cost optimization, stack recommendations, evaluation |
| **RAG-ARCHITECT.md** (~25KB) | 8-stage RAG pipeline, 8 chunking strategies, 7 embedding models, 8 vector stores, hybrid search, re-ranking, pgvector SQL |
| **AGENT-BUILDER.md** (~23KB) | 4 architecture patterns, tool design, memory systems, guardrails, debugging, production checklist |
| **PROMPT-ENGINEER.md** (~14KB) | System prompt anatomy, 7 patterns (CoT, few-shot, role-based, etc.), optimization, injection defense |
| **AI-SAFETY.md** (~14KB) | Input/output sanitization, PII detection, content moderation, responsible AI, security checklist |

## 📁 Project Structure

```
AI-Cookbook/
├── .claude/
│   ├── CLAUDE.md                    # Main project config (imports docs)
│   ├── rules/                       # Auto-loaded rules (path-scoped)
│   │   ├── python-ai.md             #   → loads for .py files
│   │   ├── dotnet-ai.md             #   → loads for .cs files
│   │   ├── testing.md               #   → loads for test files
│   │   └── security.md              #   → loads for ALL files
│   └── skills/                      # Slash commands + auto-discovery
│       ├── ai-architect/SKILL.md
│       ├── rag-setup/SKILL.md
│       ├── agent-design/SKILL.md
│       └── prompt-review/SKILL.md
├── docs/                            # Knowledge base (imported on-demand)
│   ├── AI-ENGINEER.md
│   ├── RAG-ARCHITECT.md
│   ├── AGENT-BUILDER.md
│   ├── PROMPT-ENGINEER.md
│   └── AI-SAFETY.md
├── templates/                       # Starter project templates
│   ├── python-ai-service/           # FastAPI + OpenAI + PostgreSQL
│   └── dotnet-ai-service/           # ASP.NET Core + Azure OpenAI + PostgreSQL
├── README.md
└── LICENSE
```

## 💡 How It Works

AI-Cookbook uses Claude Code's native extension system:

1. **`CLAUDE.md`** — Main instructions loaded every session. Uses `@imports` to reference docs.
2. **`.claude/rules/`** — Path-scoped rules with `paths:` frontmatter. Only load when relevant files are open, saving context tokens.
3. **`.claude/skills/`** — `SKILL.md` files with YAML frontmatter. Claude auto-discovers them or you invoke with `/command`.
4. **`docs/`** — Deep knowledge files referenced on-demand. Not loaded into context until needed.

This means zero token waste — security rules always load, Python rules only load when you're editing `.py` files, and the full RAG knowledge base only loads when you run `/rag-setup`.

## 🚀 For Your Own Projects

You don't need the whole repo. Pick what you need:

```bash
# Just want the security rules? Grab one file:
cp .claude/rules/security.md your-project/.claude/rules/

# Want all Python AI conventions?
cp .claude/rules/python-ai.md your-project/.claude/rules/
cp docs/AI-ENGINEER.md your-project/docs/

# Want everything?
cp -r .claude/ docs/ your-project/
```

## 🤝 Contributing

Contributions welcome! This follows the [Agent Skills](https://agentskills.io) open standard.

## 📄 License

MIT — Use it however you want.

---

**Built with ❤️ by [@AgenticTony](https://github.com/AgenticTony)**
