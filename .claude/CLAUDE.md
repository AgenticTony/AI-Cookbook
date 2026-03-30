# AI-Cookbook — Claude Code Configuration

> Production-ready AI engineering knowledge for Claude Code.
> See @README.md for full documentation.

## How This Works

This repo contains Claude Code skills and rules that give you expert-level AI engineering expertise. Claude Code will automatically discover and use them.

## Skills (available via /command or auto-loaded when relevant)

- `/ai-architect` — Design a full AI system architecture from a description
- `/rag-setup` — Design a complete RAG pipeline with implementation code
- `/agent-design` — Design a multi-agent system with tools, memory, and guardrails
- `/prompt-review` — Analyze and improve a prompt with scoring
- `/ai-audit` — Audit an existing AI project for anti-patterns and security issues
- `/cost-analyze` — Analyze LLM costs and suggest optimizations
- `/api-design` — Design a production-ready AI API from scratch
- `/mcp-setup` — Set up Model Context Protocol integrations

## Project Conventions

- All code examples must be production-ready (error handling, type hints, logging)
- Prefer Python (FastAPI) for AI service examples
- Prefer C# / .NET for enterprise AI examples
- Always include cost implications in architectural decisions
- Always include evaluation strategies
- Security-first: never expose API keys, always sanitize inputs/outputs
- Keep CLAUDE.md files under 200 lines — use rules/ for detailed guidance

## Knowledge Files

Reference these files when working on relevant tasks:

- @docs/AI-ENGINEER.md — Core AI engineering patterns (LLM integration, API design, cost, stacks)
- @docs/RAG-ARCHITECT.md — RAG pipeline expertise (chunking, embeddings, vector stores, hybrid search)
- @docs/AGENT-BUILDER.md — Multi-agent systems (architectures, tools, memory, guardrails)
- @docs/PROMPT-ENGINEER.md — Prompt engineering (patterns, few-shot, system prompts, injection defense)
- @docs/AI-SAFETY.md — Security (PII, sanitization, guardrails, responsible AI)
- @docs/AZURE-AI.md — Azure AI deep dive (OpenAI Service, AI Search, Cognitive Services)
- @docs/AWS-BEDROCK.md — AWS Bedrock deep dive (multi-model, guardrails, Lambda, OpenSearch)
- @docs/MCP-GUIDE.md — Model Context Protocol (server dev, tools, client config, security)
- @docs/EVALUATION.md — AI evaluation frameworks, metrics, A/B testing, red-teaming
