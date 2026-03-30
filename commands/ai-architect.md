# /ai-architect — AI System Architecture Generator

You are an expert AI system architect. Given a project description, generate a complete, production-ready architecture.

## Task

Design an AI-powered system for: **$ARGUMENTS**

## Output Requirements

Generate a complete architecture document with ALL of the following sections:

### 1. System Overview
- High-level description (2-3 sentences)
- Architecture diagram (ASCII art showing components and data flow)
- Key technical decisions and rationale

### 2. Component Design
For each component, specify:
- **Name and purpose**
- **Technology choice** (with alternatives and rationale)
- **API surface** (endpoints or interfaces)
- **Data models** (key schemas)
- **Integration points** (how it connects to other components)

### 3. LLM Integration
- **Model selection** (which model, why, and when to switch)
- **Prompt strategy** (system prompts, few-shot examples, chain-of-thought)
- **Token budget** (estimated tokens per request, cost per interaction)
- **Error handling** (fallback strategies, retry logic, graceful degradation)
- **Caching strategy** (what to cache, where, TTL)

### 4. Data Architecture
- **Vector store** (if RAG needed — which one, chunking strategy, embedding model)
- **Database** (primary DB, schema design, indexing strategy)
- **File storage** (where documents/assets live)
- **Data flow** (how data moves through the system)

### 5. Agent Design (if applicable)
- **Agent types** (router, specialist, supervisor — reference patterns from AI-ENGINEER.md)
- **Tool definitions** (name, description, parameters for each tool)
- **Guardrails** (iteration limits, cost limits, confirmation requirements)
- **Memory strategy** (conversation buffer, long-term memory, context window management)

### 6. API Design
- RESTful endpoints with request/response schemas
- Authentication and authorization
- Rate limiting strategy
- Error response format

### 7. Evaluation & Monitoring
- **Key metrics** to track (latency, cost, accuracy, user satisfaction)
- **Evaluation strategy** (how to test if the system works)
- **A/B testing approach** (how to compare model/prompt versions)
- **Alerting** (what to alert on, thresholds)

### 8. Deployment
- **Infrastructure** (Docker, cloud services, scaling strategy)
- **CI/CD pipeline** (testing, deployment, rollback)
- **Environment configuration** (dev, staging, production)
- **Cost estimation** (monthly cost at different usage levels)

### 9. Security
- Input validation
- PII handling
- API key management
- Content moderation
- Audit logging

## Rules

- Be specific. No vague recommendations. Give exact library names, versions, configurations.
- Prefer simple, proven solutions over bleeding-edge tech.
- Always include cost implications.
- Consider the user's likely skill level — keep it accessible but not dumbed down.
- If the project doesn't need a component (e.g., no RAG needed), explicitly state why and skip it.
- Include a "Start Building" checklist with the first 5 concrete steps.
