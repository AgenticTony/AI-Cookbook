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

## 🧩 Skills (8 slash commands)

Invoke with `/command-name` or Claude auto-loads them when relevant:

| Command | Description |
|---------|-------------|
| `/ai-architect` | Generate a full AI system architecture from a description |
| `/rag-setup` | Design a complete RAG pipeline with working implementation |
| `/agent-design` | Design a multi-agent system with tools, memory, and guardrails |
| `/prompt-review` | Analyze and improve a prompt with scoring and cost analysis |
| `/ai-audit` | Audit an existing AI project for anti-patterns and security holes |
| `/cost-analyze` | Analyze LLM costs and suggest optimizations |
| `/api-design` | Design a production-ready AI API from scratch |
| `/mcp-setup` | Set up Model Context Protocol integrations |

## 📏 Rules (7 auto-loaded rules)

Rules in `.claude/rules/` load automatically when working with matching files:

| Rule File | Triggers On | What It Provides |
|-----------|-------------|-----------------|
| `python-ai.md` | `**/*.py` | Python AI conventions, async patterns, error handling, FastAPI |
| `dotnet-ai.md` | `**/*.cs` | C#/.NET conventions, Azure OpenAI, DI, error handling |
| `typescript-ai.md` | `**/*.ts`, `**/*.tsx` | TypeScript AI patterns, Vercel AI SDK, streaming, error handling |
| `react-ai.md` | `**/*.tsx`, `**/components/**` | React chat UI patterns, streaming display, UX best practices |
| `docker-ai.md` | `**/Dockerfile*`, `**/docker-compose*` | Container patterns for AI services, GPU setup, networking |
| `testing.md` | `**/*.test.*`, `**/tests/**` | AI testing — mocked LLMs, RAG eval, agent testing, adversarial |
| `security.md` | All files | Input sanitization, output validation, PII handling, secret management |
| `azure-ai.md` | `**/*.cs`, `**/*.py`, `**/appsettings*` | Azure OpenAI, AI Search, Key Vault, Container Apps |
| `aws-ai.md` | `**/*.py`, `**/requirements*` | Bedrock, Lambda, OpenSearch, IAM, cost management |
| `gcp-ai.md` | `**/*.py`, `**/requirements*` | Vertex AI, Cloud Run, Secret Manager, Gemini |

## 📚 Knowledge Docs (9 reference files)

Deep reference material loaded on-demand via `@imports`:

| Doc | Size | Content |
|-----|------|---------|
| **AI-ENGINEER.md** | ~25KB | Model selection, LLM integration, API design, cost optimization, stack recommendations |
| **RAG-ARCHITECT.md** | ~25KB | 8-stage RAG pipeline, chunking, embeddings, vector stores, hybrid search, re-ranking, pgvector SQL |
| **AGENT-BUILDER.md** | ~23KB | 4 architecture patterns, tool design, memory systems, guardrails, debugging, production checklist |
| **PROMPT-ENGINEER.md** | ~14KB | System prompt anatomy, 7 patterns, few-shot rules, format enforcement, injection defense |
| **AI-SAFETY.md** | ~14KB | Input/output sanitization, PII detection, content moderation, responsible AI, security checklist |
| **AZURE-AI.md** | ~8KB | Azure OpenAI SDK, AI Search hybrid search, PTU vs PAYG, deployment patterns, cost reference |
| **AWS-BEDROCK.md** | ~8KB | Bedrock multi-model, guardrails, Lambda integration, OpenSearch RAG, cost reference |
| **MCP-GUIDE.md** | ~8KB | MCP server development (Python + TypeScript), tool design, client config, security |
| **EVALUATION.md** | ~13KB | 5-level evaluation, datasets, A/B testing, red-teaming, production monitoring |

## 📁 Project Structure

```
AI-Cookbook/
├── .claude/
│   ├── CLAUDE.md                    # Main project config
│   ├── rules/                       # Path-scoped rules (load by file type)
│   │   ├── python-ai.md             #   → *.py
│   │   ├── dotnet-ai.md             #   → *.cs
│   │   ├── typescript-ai.md         #   → *.ts, *.tsx
│   │   ├── react-ai.md              #   → *.tsx, components/
│   │   ├── docker-ai.md             #   → Dockerfile, docker-compose
│   │   ├── testing.md               #   → test files
│   │   ├── security.md              #   → ALL files
│   │   ├── azure-ai.md              #   → .cs, .py, appsettings
│   │   ├── aws-ai.md                #   → .py, requirements
│   │   └── gcp-ai.md                #   → .py, requirements
│   └── skills/                      # Slash commands
│       ├── ai-architect/SKILL.md
│       ├── rag-setup/SKILL.md
│       ├── agent-design/SKILL.md
│       ├── prompt-review/SKILL.md
│       ├── ai-audit/SKILL.md
│       ├── cost-analyze/SKILL.md
│       ├── api-design/SKILL.md
│       └── mcp-setup/SKILL.md
├── docs/                            # Knowledge base (on-demand via @imports)
│   ├── AI-ENGINEER.md
│   ├── RAG-ARCHITECT.md
│   ├── AGENT-BUILDER.md
│   ├── PROMPT-ENGINEER.md
│   ├── AI-SAFETY.md
│   ├── AZURE-AI.md
│   ├── AWS-BEDROCK.md
│   ├── MCP-GUIDE.md
│   └── EVALUATION.md
├── templates/                       # Starter projects
│   ├── python-ai-service/           # FastAPI + OpenAI + PostgreSQL
│   ├── dotnet-ai-service/           # ASP.NET Core + Azure OpenAI + PostgreSQL
│   ├── nextjs-ai-chatbot/           # Next.js 14 + Vercel AI SDK + OpenAI
│   └── langchain-rag-app/           # LangChain + ChromaDB + Streamlit
├── README.md
└── LICENSE
```

## 💡 How It Works

AI-Cookbook uses Claude Code's native extension system:

1. **`CLAUDE.md`** — Main instructions loaded every session, references docs with `@imports`
2. **`.claude/rules/`** — Path-scoped rules with `paths:` frontmatter. Only load when relevant files are open
3. **`.claude/skills/`** — `SKILL.md` files with YAML frontmatter. Auto-discovered or invoke with `/`
4. **`docs/`** — Deep knowledge loaded on-demand. Not in context until a skill references them

**Zero token waste** — security rules always load, Python rules only for `.py` files, Azure rules only for `.cs`/`.py`, and the full knowledge base only when a skill needs it.

## 🚀 Pick What You Need

```bash
# Just security rules
cp .claude/rules/security.md your-project/.claude/rules/

# Just Python AI + knowledge
cp .claude/rules/python-ai.md your-project/.claude/rules/
cp docs/AI-ENGINEER.md your-project/docs/

# Just Azure rules
cp .claude/rules/azure-ai.md your-project/.claude/rules/
cp docs/AZURE-AI.md your-project/docs/

# Everything
cp -r .claude/ docs/ your-project/
```

## 🤝 Contributing

Contributions welcome! This follows the [Agent Skills](https://agentskills.io) open standard.

## 📄 License

MIT — Use it however you want.

---

**Built with ❤️ by [@AgenticTony](https://github.com/AgenticTony)**
