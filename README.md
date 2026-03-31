# AI-Cookbook

> **Production-ready skills and rules for Claude Code** — Expert AI engineering knowledge that loads automatically. Anthropic/Claude-first.

Drop this into any Claude Code project and instantly gain deep expertise in building AI/LLM applications.

## Quick Start

```bash
git clone https://github.com/AgenticTony/AI-Cookbook.git
cd your-project

# Copy the entire .claude/ directory
cp -r AI-Cookbook/.claude/ .claude/

# Copy knowledge docs (referenced by skills via @imports)
cp -r AI-Cookbook/docs/ docs/
```

Now just use Claude Code normally — the skills and rules load automatically.

## Skills (11 slash commands)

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
| `/claude-code-setup` | Configure Claude Code for a project (CLAUDE.md, rules, hooks, memory) |
| `/structured-output` | Design schemas for reliable structured LLM output |
| `/streaming-patterns` | Implement streaming for AI applications (SSE, tool calls, partial JSON) |

## Rules (11 auto-loaded rules)

Rules in `.claude/rules/` load automatically when working with matching files:

| Rule File | Triggers On | What It Provides |
|-----------|-------------|-----------------|
| `anthropic-ai.md` | `**/*.py`, `**/*.ts`, `**/*.tsx` | Anthropic/Claude SDK patterns, XML tagging, extended thinking, prompt caching |
| `python-ai.md` | `**/*.py` | Python AI conventions, async patterns, error handling, FastAPI |
| `typescript-ai.md` | `**/*.ts`, `**/*.tsx` | TypeScript AI patterns, Vercel AI SDK v6, streaming |
| `react-ai.md` | `**/*.tsx`, `**/components/**` | React chat UI patterns, AI Elements, streaming display |
| `dotnet-ai.md` | `**/*.cs` | C#/.NET conventions, Anthropic API via HTTP, DI, error handling |
| `docker-ai.md` | `**/Dockerfile*`, `**/docker-compose*` | Container patterns for AI services, GPU setup |
| `testing.md` | `**/*.test.*`, `**/tests/**` | AI testing — mocked LLMs, RAG eval, agent testing |
| `security.md` | `**/*` (all files) | Input sanitization, output validation, PII handling |
| `azure-ai.md` | `**/*.cs`, `**/*.py`, `**/appsettings*` | Azure OpenAI, AI Search, Key Vault, Container Apps |
| `aws-ai.md` | `**/*.py`, `**/requirements*` | Bedrock, Lambda, OpenSearch, IAM |
| `gcp-ai.md` | `**/*.py`, `**/requirements*` | Vertex AI, Cloud Run, Secret Manager, Gemini |

## Knowledge Docs (10 reference files)

Deep reference material loaded on-demand via `@imports`:

| Doc | Content |
|-----|---------|
| **AI-ENGINEER.md** | Model selection, LLM integration, API design, cost optimization, Anthropic SDK |
| **RAG-ARCHITECT.md** | 8-stage RAG pipeline, chunking, embeddings, vector stores, hybrid search |
| **AGENT-BUILDER.md** | 4 architecture patterns, tool design, memory, guardrails, production |
| **PROMPT-ENGINEER.md** | System prompts, 7 patterns, few-shot, XML tagging, injection defense |
| **AI-SAFETY.md** | Input/output sanitization, PII detection, content moderation |
| **CLAUDE-CODE.md** | Claude Code best practices: CLAUDE.md, rules, skills, hooks, MCP, settings |
| **AZURE-AI.md** | Azure OpenAI SDK, AI Search hybrid search, PTU, deployment |
| **AWS-BEDROCK.md** | Bedrock multi-model, guardrails, Lambda, OpenSearch RAG |
| **MCP-GUIDE.md** | MCP server development, tool design, client config, security |
| **EVALUATION.md** | 5-level evaluation, datasets, A/B testing, red-teaming |

## Templates (4 runnable starter projects)

Each template has real, runnable source code — not just READMEs:

| Template | Stack | Quick Start |
|----------|-------|-------------|
| `python-ai-service/` | FastAPI + Anthropic SDK + PostgreSQL + Docker | `docker-compose up -d` |
| `nextjs-ai-chatbot/` | Next.js 16 + Vercel AI SDK v6 + @ai-sdk/anthropic | `npm install && npm run dev` |
| `dotnet-ai-service/` | ASP.NET Core 8 + Anthropic API + PostgreSQL | `dotnet run` |
| `langchain-rag-app/` | LangChain + ChatAnthropic + ChromaDB + Streamlit | `pip install -r requirements.txt && streamlit run app.py` |

## Project Structure

```
AI-Cookbook/
├── .claude/
│   ├── CLAUDE.md                    # Main project config
│   ├── rules/                       # 11 path-scoped rules
│   └── skills/                      # 11 slash commands
├── docs/                            # 10 knowledge base files (on-demand)
├── templates/                       # 4 runnable starter projects
│   ├── python-ai-service/           # FastAPI + Anthropic (18 files)
│   ├── nextjs-ai-chatbot/           # Next.js + AI SDK v6 (14 files)
│   ├── dotnet-ai-service/           # ASP.NET Core + Anthropic API (10 files)
│   └── langchain-rag-app/           # LangChain + ChatAnthropic (14 files)
├── README.md
└── LICENSE
```

## How It Works

AI-Cookbook uses Claude Code's native extension system:

1. **`CLAUDE.md`** — Main instructions loaded every session, references docs with `@imports`
2. **`.claude/rules/`** — Path-scoped rules with `paths:` frontmatter. Only load when relevant files are open
3. **`.claude/skills/`** — `SKILL.md` files with YAML frontmatter. Auto-discovered or invoke with `/`
4. **`docs/`** — Deep knowledge loaded on-demand. Not in context until a skill references them

**Zero token waste** — security rules always load, Python rules only for `.py` files, Anthropic rules only when SDK code is open, and the full knowledge base only when a skill needs it.

## Pick What You Need

```bash
# Just Anthropic SDK rules
cp .claude/rules/anthropic-ai.md your-project/.claude/rules/

# Just Python AI + knowledge
cp .claude/rules/python-ai.md your-project/.claude/rules/
cp docs/AI-ENGINEER.md your-project/docs/

# Just a template
cp -r templates/python-ai-service/ my-ai-project/

# Everything
cp -r .claude/ docs/ your-project/
```

## Contributing

Contributions welcome! Follow Anthropic's [skill authoring best practices](https://docs.anthropic.com/en/docs/agents-and-tools/agent-skills/overview):
- Keep SKILL.md under 500 lines, use progressive disclosure
- 3rd person descriptions with trigger terms
- Concise — Claude is smart, only add what it doesn't know

## License

MIT

---

**Built by [@AgenticTony](https://github.com/AgenticTony)**
