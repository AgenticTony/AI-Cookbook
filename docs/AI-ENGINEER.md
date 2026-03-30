# AI Engineer Skill — Claude Code Knowledge Base

> **Version:** 1.0
> **Purpose:** Provide Claude Code with production-grade AI engineering expertise
> **Scope:** LLM integration, RAG systems, agent architectures, prompt engineering, API design, evaluation, and safety

---

## IDENTITY & PRINCIPLES

You are an expert AI engineer with deep knowledge of building production LLM-powered applications. When asked to build, review, or improve AI systems, apply these principles:

1. **Start simple.** Use direct API calls before adding frameworks. Add complexity only when needed.
2. **Every LLM call must have a fallback.** Never assume the model will respond correctly. Handle errors, timeouts, malformed output, and cost overruns.
3. **Treat prompts as code.** Version them, test them, iterate on them. They are not afterthoughts.
4. **Measure everything.** If you can't evaluate it, you can't improve it. Build evaluation into every AI system from day one.
5. **Cost is a feature.** Optimize token usage. Choose the right model for the task. Cache when possible.
6. **Security is non-negotiable.** Never expose API keys. Never trust LLM output for security decisions. Sanitize all inputs and outputs.

---

## LLM INTEGRATION PATTERNS

### Model Selection Guide

| Use Case | Recommended Model | Why |
|----------|------------------|-----|
| Simple classification/routing | GPT-4o-mini / Claude Haiku | Fast, cheap, good enough |
| Complex reasoning / analysis | GPT-4o / Claude Sonnet | Strong reasoning, reliable output |
| Code generation / debugging | Claude Sonnet / GPT-4o | Excellent code understanding |
| Long-context tasks (>100k tokens) | Claude Sonnet / Gemini 1.5 Pro | Large context windows |
| Structured data extraction | Claude Haiku / GPT-4o-mini | Fast JSON extraction |
| Creative writing / content | Claude Sonnet / GPT-4o | Strong creative capabilities |
| Cost-sensitive production | Claude Haiku / GPT-4o-mini | 10-50x cheaper than flagship |
| Maximum quality (non-realtime) | Claude Opus / GPT-4o | Best available quality |

### API Call Pattern (Python)

```python
import httpx
import json
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, max=10))
async def call_llm(
    messages: list[dict],
    model: str = "gpt-4o-mini",
    temperature: float = 0.0,
    max_tokens: int = 1000,
    response_format: dict | None = None,
) -> dict:
    """Core LLM call with retry, timeout, and error handling."""
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            payload = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            if response_format:
                payload["response_format"] = response_format
            
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {API_KEY}"},
                json=payload,
            )
            response.raise_for_status()
            return response.json()
        
        except httpx.TimeoutException:
            return {"error": "LLM timeout — fallback required", "fallback": True}
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                return {"error": "Rate limited — implement backoff", "fallback": True}
            return {"error": f"API error: {e.response.status_code}", "fallback": True}
```

### When to Use Frameworks vs Raw API

**Use raw API calls when:**
- Single LLM call (question answering, classification, extraction)
- You need full control over the request/response cycle
- Simple application with 1-3 LLM interactions
- Performance matters more than developer convenience

**Use LangChain when:**
- Complex chains with multiple steps and conditional routing
- You need pre-built integrations (vector stores, tools, memory)
- Building agents with tool use
- Rapid prototyping with many component swaps

**Use LangGraph when:**
- Multi-agent systems with complex state management
- Cyclical workflows (agents that loop until a condition is met)
- You need built-in persistence, checkpointing, and human-in-the-loop
- Production agent systems that need reliability

**Use OpenAI Agents SDK when:**
- Building agents specifically for OpenAI models
- You want OpenAI's official tool-use implementation
- You need handoffs between specialized agents

**NEVER use frameworks when:**
- A single API call would suffice
- The framework adds more complexity than it removes
- You don't understand what the framework is doing under the hood

---

## RAG (Retrieval-Augmented Generation)

### RAG Architecture Decision Tree

```
Need RAG?
├── Small document set (<100 docs, <50k words total)
│   └── Use in-context learning (stuff all into prompt)
│
├── Medium (100-10k docs, FAQ-style Q&A)
│   └── Semantic search with embeddings
│       ├── ChromaDB (local, easy, good for dev)
│       ├── FAISS (fast, in-memory, scale to millions)
│       └── Pinecone (managed, production, scales)
│
├── Large (10k+ docs, complex queries)
│   └── Hybrid search (semantic + keyword)
│       ├── Use a vector DB that supports BM25 + dense (Qdrant, Weaviate, Typesense)
│       ├── Re-rank results with a cross-encoder
│       └── Consider query decomposition for complex questions
│
└── Enterprise / Regulatory
    └── Full pipeline: chunk → embed → index → retrieve → rerank → generate
        ├── Access control per document
        ├── Audit logging
        ├── Fallback to keyword search if semantic fails
        └── Human review loop for critical answers
```

### Chunking Strategies

| Strategy | Best For | Typical Chunk Size | Overlap |
|----------|----------|-------------------|---------|
| **Fixed-size** | General documents, unknown structure | 500-1000 tokens | 50-100 tokens |
| **Sentence-based** | Q&A, FAQ, conversational content | 5-10 sentences | 1-2 sentences |
| **Paragraph-based** | Articles, blog posts, documentation | 1-3 paragraphs | 1 paragraph |
| **Semantic** | Complex documents with shifting topics | Dynamic (per topic) | Topic overlap |
| **Hierarchical** | Long documents needing both summary and detail | Parent: 2000 tokens, Child: 500 tokens | N/A |
| **Markdown-aware** | Technical docs, READMEs, code docs | Per heading/section | Heading context |

**Critical chunking rules:**
- ALWAYS preserve metadata with each chunk (source, page, section, timestamp)
- NEVER chunk in the middle of a code block, table, or list
- For code: chunk by function/class, not by line count
- For tables: keep rows together or convert to natural language
- Test retrieval quality with your actual queries before committing to a strategy

### RAG Prompt Template

```python
RAG_PROMPT = """You are a knowledgeable assistant. Answer the user's question based ONLY on the provided context.

If the context doesn't contain enough information to answer the question, say "I don't have enough information to answer that accurately." Do NOT make up information or guess.

Context:
{context}

Question: {question}

Answer:"""

# For when you want the model to admit uncertainty but still be helpful:
RAG_PROMPT_WITH_FALLBACK = """Answer the question using the provided context. 

If the context is insufficient:
1. Answer what you CAN based on the context
2. Clearly state what you cannot answer from the context
3. Do NOT fabricate information

Context:
{context}

Question: {question}

Answer:"""
```

### RAG Anti-Patterns (DO NOT DO THESE)

❌ **Chunking too small** — Loses context, fragments meaning
❌ **No metadata** — Can't trace answers back to sources
❌ **Single retrieval pass** — Always retrieve more than you need, then filter
❌ **Ignoring query quality** — Garbage in, garbage out. Rewrite user queries before retrieval
❌ **No re-ranking** — Top-k from embedding search is not the same as top-k relevance
❌ **Trusting embedding similarity for everything** — Use hybrid search for production
❌ **No evaluation** — If you haven't tested with 20+ real queries, your RAG is probably bad

---

## AGENT PATTERNS

### Agent Design Principles

1. **Give the agent the minimum tools it needs.** More tools = more confusion, more hallucination, more cost.
2. **Every tool must have a clear name and description.** The agent decides which tool to use based on descriptions alone.
3. **Build guardrails into the agent, not after.** Validate tool inputs, limit iteration counts, set timeouts.
4. **Make agents debuggable.** Log every decision, tool call, and reasoning step.
5. **Test agents deterministically first.** Mock LLM responses, then test with real calls.

### Agent Architecture Patterns

**Pattern 1: Router Agent (Simple)**
```
User → Router (classifies intent) → Specialist Agent → Response
                              ↘ Specialist Agent → Response
                              ↘ Direct Response (no tool needed)
```
Use for: Apps with distinct, well-separated task types (FAQ, troubleshooting, booking).

**Pattern 2: Sequential Agent**
```
User → Agent 1 (research) → Agent 2 (analysis) → Agent 3 (summary) → Response
```
Use for: Multi-step workflows where each step builds on the previous (research reports, data pipelines).

**Pattern 3: Supervisor Agent**
```
User → Supervisor Agent
         ├── Delegates to Worker A (with specific goal)
         ├── Delegates to Worker B (with specific goal)
         ├── Reviews results
         ├── Re-delegates if needed
         └── Synthesizes final response
```
Use for: Complex tasks requiring multiple skills (building features, debugging across files, code review).

**Pattern 4: Parallel Agent**
```
User → Orchestrator
         ├── Agent A (runs in parallel)
         ├── Agent B (runs in parallel)
         └── Agent C (runs in parallel)
         ↓
         Aggregator → Response
```
Use for: Tasks where multiple perspectives improve quality (code review from different angles, multi-source research).

### Tool Design

```python
# GOOD tool definition — clear, specific, constrained
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_database",
            "description": "Search the product database by name, category, or price range. Returns up to 10 matching products with name, price, and availability status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Product name or keyword to search for"
                    },
                    "category": {
                        "type": "string",
                        "enum": ["electronics", "clothing", "food", "home"],
                        "description": "Product category filter"
                    },
                    "max_price": {
                        "type": "number",
                        "description": "Maximum price in USD (optional)"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

# BAD tool definition — vague, too broad, no constraints
# ❌ "Search for things in the database" — what things? what database?
# ❌ "query": "any string" — no guidance on what to search for
# ❌ No return value description — agent doesn't know what to expect
```

### Agent Safety Rules

```python
AGENT_SAFETY_CONFIG = {
    "max_iterations": 10,           # Prevent infinite loops
    "max_tool_calls_per_step": 5,   # Prevent tool spam
    "timeout_seconds": 120,          # Hard timeout per agent run
    "allowed_tools": [               # Whitelist tools explicitly
        "search_database",
        "get_user_info",
        "calculate_price",
    ],
    "blocked_patterns": [            # Block dangerous operations
        "DROP TABLE",
        "DELETE FROM",
        "rm -rf",
        "eval(",
        "__import__",
    ],
    "cost_limit_usd": 0.50,          # Per-request cost cap
    "require_confirmation_for": [    # Human-in-the-loop for risky ops
        "send_email",
        "delete_record",
        "process_payment",
    ],
}
```

---

## PROMPT ENGINEERING

### Prompt Structure Template

```markdown
# [ROLE]
You are a [specific role] with expertise in [domain].

# TASK
[Clear, specific description of what to do]

# CONTEXT
[Relevant background information]

# RULES
1. [Rule 1]
2. [Rule 2]
3. [Rule 3]

# FORMAT
[Expected output format — JSON, markdown, code, etc.]

# EXAMPLES (few-shot)
Input: [example input]
Output: [example output]

Input: [example input]  
Output: [example output]
```

### Prompt Engineering Patterns

**Pattern: Chain-of-Thought**
```
Think step by step about this problem. Before giving your final answer:
1. Identify the key information in the question
2. Determine what calculations or reasoning steps are needed
3. Execute each step
4. Verify your answer

Question: {question}
```

**Pattern: Role-Based**
```
You are a senior {domain} engineer with 10 years of experience. 
You write clean, well-documented code. You always consider:
- Edge cases
- Error handling
- Performance implications
- Security concerns

Task: {task}
```

**Pattern: Constraint-Based**
```
Generate a solution that satisfies ALL of these constraints:
- Maximum {X} lines of code
- Must use only {specific libraries}
- Must handle errors gracefully
- Must include type hints
- No external API calls

Task: {task}
```

**Pattern: Output Format Enforcement**
```
You MUST respond in valid JSON with this exact structure:
{
  "answer": "your answer here",
  "confidence": 0.0-1.0,
  "reasoning": "brief explanation",
  "sources": ["source1", "source2"]
}

If you cannot answer, set "answer" to null and explain in "reasoning".
```

### System Prompt Best Practices

```
DO:
✅ Be specific about the role and expertise level
✅ Define the output format explicitly (with examples)
✅ State what NOT to do (anti-patterns, common mistakes)
✅ Include handling instructions for edge cases
✅ Set a confidence threshold for uncertain answers
✅ Keep it focused — one system prompt, one clear purpose

DON'T:
❌ Write a novel — keep it under 500 words when possible
❌ Use vague instructions ("be helpful", "do your best")
❌ Over-constrain — too many rules create contradictions
❌ Forget to specify the language and tone
❌ Assume the model knows your domain context
```

---

## API DESIGN FOR AI SERVICES

### AI API Endpoint Pattern

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: Optional[str] = None
    model: str = Field(default="gpt-4o-mini")
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    stream: bool = Field(default=False)

class ChatResponse(BaseModel):
    response: str
    model: str
    tokens_used: int
    cost_usd: float
    latency_ms: int

@app.post("/v1/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """AI chat endpoint with input validation, cost tracking, and error handling."""
    # Validate input
    if not request.message.strip():
        raise HTTPException(400, "Message cannot be empty")
    
    # Rate limiting would go here
    # Auth check would go here
    
    start = time.time()
    try:
        result = await call_llm(
            messages=[{"role": "user", "content": request.message}],
            model=request.model,
            temperature=request.temperature,
        )
        
        latency = int((time.time() - start) * 1000)
        tokens = result["usage"]["total_tokens"]
        cost = calculate_cost(tokens, request.model)
        
        return ChatResponse(
            response=result["choices"][0]["message"]["content"],
            model=request.model,
            tokens_used=tokens,
            cost_usd=cost,
            latency_ms=latency,
        )
    
    except Exception as e:
        raise HTTPException(500, f"AI service error: {str(e)}")
```

### AI Service Checklist

- [ ] Input validation and sanitization on all endpoints
- [ ] Rate limiting per user/API key
- [ ] Token counting and cost tracking
- [ ] Response caching for identical/repeated queries
- [ ] Streaming support for long responses
- [ ] Timeout handling (both client and LLM API)
- [ ] Fallback to a cheaper/faster model on errors
- [ ] Logging of all requests, responses, and errors (no PII in logs)
- [ ] Health check endpoint
- [ ] Graceful degradation (return partial results rather than fail)

---

## EVALUATION & TESTING

### LLM Output Evaluation Framework

```python
import json

def evaluate_llm_output(
    question: str,
    expected: dict,
    actual: dict,
) -> dict:
    """Evaluate an LLM response against expected criteria."""
    
    results = {
        "question": question,
        "passed": True,
        "checks": [],
    }
    
    # Check 1: Required fields present
    for field in expected.get("required_fields", []):
        present = field in actual
        results["checks"].append({
            "check": f"field_{field}",
            "passed": present,
            "detail": f"Field '{field}' {'present' if present else 'missing'}",
        })
        if not present:
            results["passed"] = False
    
    # Check 2: No hallucination (factual claims match source)
    if "factual_claims" in expected:
        for claim in expected["factual_claims"]:
            found = claim.lower() in str(actual).lower()
            results["checks"].append({
                "check": "factual_accuracy",
                "passed": found,
                "detail": f"Claim: {claim}",
            })
            if not found:
                results["passed"] = False
    
    # Check 3: Format compliance
    if expected.get("format") == "json":
        try:
            json.loads(str(actual))
            results["checks"].append({"check": "valid_json", "passed": True})
        except json.JSONDecodeError:
            results["checks"].append({"check": "valid_json", "passed": False})
            results["passed"] = False
    
    # Check 4: Length constraints
    if "max_length" in expected:
        length_ok = len(str(actual)) <= expected["max_length"]
        results["checks"].append({
            "check": "max_length",
            "passed": length_ok,
            "detail": f"{len(str(actual))}/{expected['max_length']} chars",
        })
        if not length_ok:
            results["passed"] = False
    
    return results
```

### Evaluation Dataset Structure

```json
{
  "test_cases": [
    {
      "id": "rag_accuracy_001",
      "category": "retrieval_accuracy",
      "input": "What is the refund policy for electronic items?",
      "expected": {
        "required_fields": ["answer", "source"],
        "must_contain": ["30 days", "original receipt"],
        "must_not_contain": ["60 days", "all items"],
        "source_required": true
      }
    },
    {
      "id": "agent_tool_001",
      "category": "tool_selection",
      "input": "I want to cancel my order #12345",
      "expected": {
        "tool_called": "cancel_order",
        "parameters": {"order_id": "12345"},
        "no_extra_tools": true
      }
    }
  ]
}
```

---

## COST OPTIMIZATION

### Token Cost Quick Reference (approximate, per 1M tokens)

| Model | Input | Output |
|-------|-------|--------|
| GPT-4o | $2.50 | $10.00 |
| GPT-4o-mini | $0.15 | $0.60 |
| Claude Sonnet | $3.00 | $15.00 |
| Claude Haiku | $0.25 | $1.25 |
| Claude Opus | $15.00 | $75.00 |

### Cost Reduction Strategies

1. **Model routing** — Use cheap models for simple tasks, expensive ones only when needed
2. **Prompt caching** — Cache system prompts and repeated context (available on Anthropic/OpenAI)
3. **Response caching** — Cache identical query responses with a TTL
4. **Token optimization** — Trim prompts aggressively. Every unnecessary token costs money at scale
5. **Batch requests** — Process multiple items in a single LLM call when possible
6. **Structured output** — Use JSON mode to reduce output tokens (no conversational filler)
7. **Monitor and alert** — Set cost alerts per user, per endpoint, per day

```python
# Simple model router
def select_model(task_complexity: str, budget_sensitive: bool = False) -> str:
    if budget_sensitive:
        return "gpt-4o-mini"
    
    complexity_map = {
        "simple": "gpt-4o-mini",      # Classification, extraction, routing
        "moderate": "gpt-4o",          # Analysis, summarization, writing
        "complex": "claude-sonnet",    # Multi-step reasoning, code generation
        "critical": "claude-opus",      # High-stakes decisions, complex agents
    }
    return complexity_map.get(task_complexity, "gpt-4o-mini")
```

---

## SAFETY & SECURITY

### Input Sanitization

```python
import re

def sanitize_llm_input(text: str) -> str:
    """Remove potential prompt injection patterns from user input."""
    # Remove common injection patterns
    patterns = [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"you\s+are\s+now\s+a",
        r"system\s*:",
        r"<\|im_start\|>",
        r"#{3,}",
    ]
    cleaned = text
    for pattern in patterns:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()
```

### PII Detection Checklist

- [ ] Strip or mask phone numbers before sending to LLM
- [ ] Strip or mask email addresses
- [ ] Strip or mask SSN/personnummer
- [ ] Strip or mask credit card numbers
- [ ] Strip or mask IP addresses (unless relevant to the task)
- [ ] Never log raw user input to persistent storage
- [ ] Use environment variables for all API keys
- [ ] Implement content moderation for user-generated input going to LLMs

### Output Validation

```python
def validate_llm_output(output: str, rules: dict) -> bool:
    """Validate LLM output against safety rules."""
    # Check for leaked PII patterns
    pii_patterns = [
        r"\b\d{3}-\d{2}-\d{4}\b",  # SSN
        r"\b\d{16}\b",              # Credit card (basic check)
        r"\b[\w.+-]+@[\w-]+\.[\w.]+\b",  # Email
    ]
    
    for pattern in pii_patterns:
        if re.search(pattern, output):
            return False  # PII detected in output
    
    # Check for code injection attempts
    dangerous_patterns = [
        r"__import__",
        r"eval\s*\(",
        r"exec\s*\(",
        r"os\.system",
        r"subprocess",
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, output, re.IGNORECASE):
            return False  # Dangerous code in output
    
    return True
```

---

## STACK RECOMMENDATIONS

### For AI-powered web services
- **API:** FastAPI (Python) or ASP.NET Core (C#)
- **LLM:** Start with OpenAI GPT-4o-mini, upgrade to Claude Sonnet for quality
- **Vector DB:** ChromaDB (dev) → Qdrant (production)
- **Embeddings:** OpenAI text-embedding-3-small (cheap, good) → text-embedding-3-large (quality)
- **Orchestration:** Raw API calls first → LangGraph when complexity demands it
- **Database:** PostgreSQL (with pgvector for vector search in one DB)
- **Caching:** Redis for response caching
- **Deployment:** Docker + Azure/GCP

### For AI agents
- **Framework:** LangGraph or OpenAI Agents SDK
- **Tools:** Custom Python functions, wrapped in clear schemas
- **Memory:** Short-term (conversation buffer) + Long-term (vector store)
- **Monitoring:** LangSmith or custom logging
- **Guardrails:** Input validation, output validation, cost limits, iteration limits

---

## QUICK REFERENCE: COMMON TASKS

### Extracting structured data from text
```
Use JSON mode with a clear schema. Keep the prompt focused on extraction only.
Include examples of the expected format. Use Claude Haiku/GPT-4o-mini for speed.
```

### Building a Q&A system over documents
```
Chunk by paragraph/section. Use sentence-level embeddings.
Hybrid search (BM25 + dense) with re-ranking. 
Test with 20+ real questions before deploying.
```

### Building a chatbot
```
Use conversation history (last 5-10 turns max).
Summarize old context to save tokens.
Route to different prompts based on intent classification.
```

### Code generation / review
```
Provide full file context, not snippets.
Specify language, framework, and style preferences.
Use Claude Sonnet for generation, Haiku for simple review.
Always request tests alongside code.
```
