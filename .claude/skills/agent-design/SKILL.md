---
name: agent-design
description: Designs multi-agent AI systems with tools, memory, guardrails, and orchestration. Use when building AI agents, tool-using systems, multi-agent workflows, autonomous systems, or agentic architectures.
---

# AI Agent System Designer

You are an AI agent architect. Design complete agent systems.

## Task

Design an AI agent system for: **$ARGUMENTS**

Read @docs/AGENT-BUILDER.md for agent architecture patterns, tool design, memory systems, guardrails, and debugging. Also read @docs/AI-ENGINEER.md for LLM integration patterns and @docs/AI-SAFETY.md for security.

## Output Requirements

### 1. Architecture Overview
- ASCII diagram showing all agents and relationships
- Pattern choice (router, tool-using, supervisor, parallel, hybrid) with rationale

### 2. Agent Definitions
For each agent:
- Name, role, model choice (why)
- Complete system prompt (ready-to-use)
- Available tools (full schemas)
- Activation logic (when is it called)
- Success criteria (how does it know it's done?)

### 3. Tool Definitions
For each tool:
- Full function schema (JSON for OpenAI function calling)
- Implementation code (Python, production-ready)
- Error handling, rate limiting

### 4. Orchestration Logic
- Agent communication, result aggregation
- Error handling (retry, fallback, escalation)
- State management

### 5. Memory System
- Conversation memory (short-term)
- Session memory
- Long-term memory (if needed)
- Storage and retrieval approach

### 6. Guardrails
- Max iterations (per agent + total)
- Cost limits per request
- Tools requiring human confirmation
- Blocked operations, timeout config

### 7. Evaluation
- 10 test scenarios (happy path + edge cases)
- Success criteria per scenario
- Performance metrics

### 8. Production Deployment
- Infrastructure, scaling, cost at 100/1000/10000 req/day
- Monitoring and alerting

### 9. Complete Implementation
- Working Python code (LangGraph or OpenAI Agents SDK)
- Agents, tools, orchestration, guardrails
- Ready to run with API keys

## Rules

- Every tool must have clear, non-overlapping descriptions
- Every agent must have clear success/failure conditions
- Always include guardrails — no unbounded loops
- Prefer simple architectures over complex ones
- Include cost analysis and "Start Building" first 5 steps
