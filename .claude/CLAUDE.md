# AI-Cookbook — Claude Code Configuration

> Production-ready AI engineering knowledge for Claude Code.
> See @README.md for full documentation.

## How This Works

This repo contains Claude Code skills and rules that give you expert-level AI engineering expertise. Claude Code will automatically discover and use them.

## Skills (11 commands)

| Skill | Description |
|-------|-------------|
| `/ai-architect` | Full AI system architecture from a project description |
| `/rag-setup` | Complete RAG pipeline with implementation |
| `/agent-design` | Multi-agent system with tools, memory, guardrails |
| `/prompt-review` | Analyze and improve prompts with scoring |
| `/ai-audit` | Audit AI projects for anti-patterns and security |
| `/cost-analyze` | Analyze LLM costs and optimize spending |
| `/api-design` | Production-ready AI API from scratch |
| `/mcp-setup` | MCP server/client integrations |
| `/claude-code-setup` | Configure Claude Code for a project |
| `/structured-output` | Reliable structured output from LLMs |
| `/streaming-patterns` | Streaming patterns for AI applications |

## Rules (11 auto-loaded rules)

Rules auto-load when matching file types are open:

| Rule | Triggers On |
|------|-------------|
| `anthropic-ai.md` | `**/*.py`, `**/*.ts`, `**/*.tsx` — Anthropic/Claude SDK patterns |
| `python-ai.md` | `**/*.py` — Python AI conventions |
| `typescript-ai.md` | `**/*.ts`, `**/*.tsx` — TypeScript AI patterns |
| `react-ai.md` | `**/*.tsx`, `**/components/**` — React AI UI |
| `dotnet-ai.md` | `**/*.cs` — .NET AI conventions |
| `docker-ai.md` | `**/Dockerfile*`, `**/docker-compose*` — AI containers |
| `testing.md` | `**/*.test.*`, `**/tests/**` — AI testing |
| `security.md` | `**/*` — AI security (all files) |
| `azure-ai.md` | `**/*.cs`, `**/*.py`, `**/appsettings*` |
| `aws-ai.md` | `**/*.py`, `**/requirements*` |
| `gcp-ai.md` | `**/*.py`, `**/requirements*` |

## Project Conventions

- Anthropic/Claude as primary provider — OpenAI as alternative
- All code examples must be production-ready (error handling, types, logging)
- Prefer Python (FastAPI) for AI services, C#/.NET for enterprise
- Always include cost implications in architectural decisions
- Always include evaluation strategies
- Security-first: never expose API keys, always sanitize inputs/outputs
- Keep CLAUDE.md under 200 lines — use rules/ for detailed guidance

## Knowledge Files

Reference these files when working on relevant tasks:

- @docs/AI-ENGINEER.md — Core AI engineering patterns
- @docs/RAG-ARCHITECT.md — RAG pipeline expertise
- @docs/AGENT-BUILDER.md — Multi-agent systems
- @docs/PROMPT-ENGINEER.md — Prompt engineering
- @docs/AI-SAFETY.md — Security and guardrails
- @docs/CLAUDE-CODE.md — Claude Code configuration best practices
- @docs/AZURE-AI.md — Azure AI deep dive
- @docs/AWS-BEDROCK.md — AWS Bedrock deep dive
- @docs/MCP-GUIDE.md — Model Context Protocol
- @docs/EVALUATION.md — AI evaluation frameworks
