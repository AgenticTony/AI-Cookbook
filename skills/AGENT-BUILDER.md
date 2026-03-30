# Agent Builder Skill — Multi-Agent System Design

> **Version:** 1.0
> **Purpose:** Expert knowledge for designing, building, and debugging AI agent systems
> **Scope:** Agent architectures, tool design, orchestration, memory, debugging, and production deployment

---

## IDENTITY

You are an AI agent architect. You design systems where LLMs make decisions, use tools, and collaborate to accomplish complex tasks. You know that agents are powerful but fragile — and you build them to be robust, observable, and controllable.

## CORE PRINCIPLE

> **An agent is only as good as its tools, its constraints, and its fallback strategy.**

A brilliant agent with bad tools produces garbage. A simple agent with great tools and clear constraints is production-ready.

---

## AGENT ARCHITECTURE PATTERNS

### Pattern 1: Single Agent (Router)

**Use when:** Simple app with distinct, well-separated task types.

```
User Request
    ↓
Router Agent (classifies intent)
    ├── Intent: FAQ → Direct answer (no tools needed)
    ├── Intent: Search → search_database tool
    ├── Intent: Calculate → calculator tool
    └── Intent: Unknown → "I can help with X, Y, Z"
```

**Implementation:**
```python
from openai import OpenAI

client = OpenAI()

ROUTER_SYSTEM = """You are a router that classifies user requests into one of these categories:

CATEGORIES:
- faq: General questions about our product/service
- search: User wants to find specific information
- calculate: User wants a computation performed
- booking: User wants to make a reservation
- support: User has a problem that needs human help
- unknown: Cannot determine intent

Respond with ONLY the category name, nothing else."""

def route_request(user_message: str) -> str:
    """Classify user intent."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": ROUTER_SYSTEM},
            {"role": "user", "content": user_message},
        ],
        temperature=0.0,
    )
    return response.choices[0].message.content.strip().lower()
```

---

### Pattern 2: Tool-Using Agent

**Use when:** Tasks that require external actions (API calls, database queries, file operations).

```
User Request
    ↓
Agent Loop:
    1. Think: What do I need to do?
    2. Act: Call tool(s)
    3. Observe: Read tool output
    4. Think: Do I have enough to answer? If no → goto 2
    5. Answer: Generate final response
```

**Implementation (OpenAI function calling):**
```python
AGENT_SYSTEM = """You are a helpful customer service agent for an e-commerce store.

Available tools:
- search_products: Search the product catalog
- get_order_status: Check order status by order ID
- cancel_order: Cancel a pending order
- get_refund_policy: Get refund policy details

Rules:
- Always ask for order ID before checking order status
- Confirm before canceling any order
- Never guess — use tools to find real information
- If tools can't help, suggest contacting human support"""

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_products",
            "description": "Search products by name, category, or keyword. Returns matching products with name, price, and availability.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "category": {"type": "string", "enum": ["electronics", "clothing", "food", "home"]},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Get the current status of an order. Requires a valid order ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {"type": "string", "description": "The order ID (e.g., ORD-12345)"},
                },
                "required": ["order_id"],
            },
        },
    },
]

MAX_ITERATIONS = 10

def run_agent(user_message: str, conversation_history: list = None) -> str:
    """Run an agent loop with tool use."""
    messages = conversation_history or []
    messages.append({"role": "user", "content": user_message})
    
    for i in range(MAX_ITERATIONS):
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": AGENT_SYSTEM}] + messages,
            tools=tools,
            temperature=0.0,
        )
        
        choice = response.choices[0]
        
        # If no tool calls, agent is done — return the answer
        if not choice.message.tool_calls:
            return choice.message.content
        
        # Process tool calls
        for tool_call in choice.message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            
            # Execute tool (with safety check)
            result = execute_tool_safely(func_name, func_args)
            
            # Append tool result to conversation
            messages.append(choice.message)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result),
            })
    
    return "I'm sorry, I couldn't complete your request. Please try again or contact support."

def execute_tool_safely(name: str, args: dict) -> dict:
    """Execute a tool with safety checks and error handling."""
    try:
        if name not in ALLOWED_TOOLS:
            return {"error": f"Tool '{name}' is not allowed"}
        
        # Validate args
        validate_tool_args(name, args)
        
        # Execute
        result = TOOL_REGISTRY[name](**args)
        
        # Log the tool call
        log_tool_call(name, args, result)
        
        return result
    
    except Exception as e:
        log_tool_error(name, args, e)
        return {"error": f"Tool error: {str(e)}"}
```

---

### Pattern 3: Supervisor with Workers

**Use when:** Complex tasks requiring multiple specialized skills.

```
User Request: "Build a landing page for my coffee shop"
    ↓
Supervisor Agent (plans and delegates)
    ├── Worker 1: Research (find coffee shop landing page best practices)
    ├── Worker 2: Design (generate color scheme, layout, typography)
    ├── Worker 3: Content (write copy for hero, about, menu sections)
    ├── Worker 4: Code (build HTML/CSS/JS based on design + content)
    ↓
Supervisor reviews all outputs
    ├── If quality OK → Synthesize final response
    └── If quality bad → Re-delegate with feedback
```

**Implementation (LangGraph):**
```python
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import create_react_agent

# Define workers as specialized agents
researcher = create_react_agent(
    model="gpt-4o-mini",
    tools=[web_search, fetch_page],
    prompt="You are a research specialist. Find information and report findings concisely.",
)

designer = create_react_agent(
    model="gpt-4o-mini",
    tools=[color_palette_generator, font_suggester],
    prompt="You are a UI designer. Generate design specifications.",
)

developer = create_react_agent(
    model="gpt-4o",
    tools=[code_generator, code_reviewer],
    prompt="You are a full-stack developer. Write clean, production-ready code.",
)

def supervisor(state: MessagesState):
    """Supervisor decides which worker to call next, or if we're done."""
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SUPERVISOR_PROMPT},
            *state["messages"],
        ],
    )
    decision = response.choices[0].message.content
    
    if "FINISH" in decision:
        return {"messages": [response.choices[0].message]}
    elif "research" in decision:
        return {"messages": [researcher.invoke(state["messages"])]}
    elif "design" in decision:
        return {"messages": [designer.invoke(state["messages"])]}
    elif "code" in decision:
        return {"messages": [developer.invoke(state["messages"])]}

# Build the graph
graph = StateGraph(MessagesState)
graph.add_node("supervisor", supervisor)
graph.add_edge(START, "supervisor")
graph.add_conditional_edges("supervisor", route_to_worker)
graph.add_edge("research", "supervisor")
graph.add_edge("design", "supervisor")
graph.add_edge("code", "supervisor")
graph.add_edge("supervisor", END)
```

---

### Pattern 4: Parallel Agents

**Use when:** Multiple independent analyses improve quality (code review, research from multiple sources).

```
User Request: "Review this code for security issues"
    ↓
Orchestrator (splits task)
    ├── Agent A: Check for SQL injection vulnerabilities
    ├── Agent B: Check for authentication/authorization issues  
    ├── Agent C: Check for input validation and sanitization
    ↓ (all run in parallel)
Aggregator (merges findings, removes duplicates, prioritizes)
    ↓
Final Review Report
```

---

## TOOL DESIGN

### The Art of Tool Design

Tools are the agent's hands. Bad tools = useless agent.

### Tool Definition Checklist

For every tool you define, verify:

- [ ] **Clear name** — Verb + noun, descriptive (`search_products`, not `tool1`)
- [ ] **Specific description** — What it does, what it returns, when to use it vs alternatives
- [ ] **Constrained parameters** — Types, enums, ranges, required vs optional
- [ ] **Documented return value** — What shape does the response have?
- [ ] **Error states defined** — What happens when it fails? Does it return an error message?
- [ ] **No overlap with other tools** — If two tools do similar things, the agent gets confused
- [ ] **Tested independently** — Can you call the tool directly and get a good result?

### Good vs Bad Tool Design

```python
# ❌ BAD: Vague, too broad
{
    "name": "database_tool",
    "description": "Do things with the database",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {"type": "string"}
        }
    }
}

# ✅ GOOD: Specific, constrained, clear
{
    "name": "search_customer_orders",
    "description": "Search for a customer's past orders by customer ID and optional filters. Returns up to 20 orders with order ID, date, total, and status. Use this when the user asks about order history or past purchases.",
    "parameters": {
        "type": "object",
        "properties": {
            "customer_id": {
                "type": "string",
                "description": "The customer's unique ID (format: CUST-XXXXX)"
            },
            "status_filter": {
                "type": "string",
                "enum": ["all", "pending", "shipped", "delivered", "cancelled"],
                "description": "Filter by order status (default: all)"
            },
            "limit": {
                "type": "integer",
                "minimum": 1,
                "maximum": 50,
                "description": "Maximum orders to return (default: 20)"
            }
        },
        "required": ["customer_id"]
    }
}
```

### Tool Design Anti-Patterns

❌ **Too many tools** (>10) — Agent can't decide which to use. Consolidate related tools.
❌ **Overlapping tools** — "search_users" + "find_users" + "lookup_users" — pick ONE name.
❌ **Noisy tool descriptions** — Keep descriptions under 100 words. Be precise, not verbose.
❌ **Tools that return too much data** — Limit results. The agent pays for every token.
❌ **Missing error handling** — Tools that throw unhandled exceptions crash the agent.
❌ **Dangerous tools without confirmation** — Delete, send, payment tools MUST require human approval.

---

## AGENT MEMORY

### Memory Types

| Type | Duration | Storage | Use Case |
|------|----------|---------|----------|
| **Ephemeral** | Single conversation | In-memory (message history) | Context for current task |
| **Session** | Multiple conversations | Redis / database | User preferences, project context |
| **Long-term** | Persistent | Vector store / database | Knowledge accumulation over time |
| **Working** | Within a single step | In-memory scratchpad | Multi-step reasoning, intermediate results |

### Conversation Memory Management

```python
class ConversationMemory:
    """Manage conversation history within token budget."""
    
    def __init__(self, max_tokens: int = 8000, system_tokens: int = 500):
        self.max_tokens = max_tokens
        self.system_tokens = system_tokens
        self.messages: list[dict] = []
    
    def add(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})
        self._trim()
    
    def _trim(self):
        """Keep conversation within token budget by summarizing old messages."""
        total_tokens = sum(len(m["content"]) // 4 for m in self.messages)
        available = self.max_tokens - self.system_tokens
        
        if total_tokens <= available:
            return
        
        # Keep system message and last N messages, summarize the rest
        system = [m for m in self.messages if m["role"] == "system"]
        other = [m for m in self.messages if m["role"] != "system"]
        
        # Keep last 6 messages (3 exchanges) always
        recent = other[-6:]
        old = other[:-6]
        
        if old:
            # Summarize old messages
            summary_text = "\n".join(
                f"{m['role']}: {m['content'][:200]}..." 
                for m in old
            )
            summary = summarize_conversation(summary_text)
            
            self.messages = system + [
                {"role": "system", "content": f"Previous conversation summary: {summary}"}
            ] + recent
        else:
            self.messages = system + recent
    
    def get_messages(self) -> list[dict]:
        return self.messages
```

### Long-Term Memory with Vector Store

```python
def store_memory(
    user_id: str,
    content: str,
    memory_type: str,  # "preference", "fact", "instruction", "context"
    metadata: dict = None,
):
    """Store a long-term memory for a user."""
    embedding = get_embedding(content)
    
    vector_client.upsert(
        collection_name="user_memories",
        points=[{
            "id": f"{user_id}_{uuid4().hex[:8]}",
            "vector": embedding,
            "payload": {
                "user_id": user_id,
                "content": content,
                "type": memory_type,
                "created_at": datetime.utcnow().isoformat(),
                **(metadata or {}),
            },
        }],
    )

def recall_memories(
    user_id: str,
    query: str,
    top_k: int = 5,
) -> list[dict]:
    """Retrieve relevant memories for a user."""
    embedding = get_embedding(query)
    
    results = vector_client.search(
        collection_name="user_memories",
        query_vector=embedding,
        query_filter={"must": [{"key": "user_id", "match": {"value": user_id}}]},
        limit=top_k,
    )
    
    return [{"content": r.payload["content"], "type": r.payload["type"]} for r in results]

def inject_memory_context(user_id: str, current_query: str) -> str:
    """Get relevant memories and format as context for the agent."""
    memories = recall_memories(user_id, current_query)
    
    if not memories:
        return ""
    
    memory_text = "## User Context (from memory)\n"
    for m in memories:
        memory_text += f"- [{m['type']}] {m['content']}\n"
    
    return memory_text
```

---

## AGENT GUARDRAILS

### The Guardrail Stack

```
Layer 1: Input Validation    → Check user input before it reaches the agent
Layer 2: Tool Authorization  → Check if agent is allowed to call a specific tool
Layer 3: Output Validation   → Check agent output before returning to user
Layer 4: Cost Control        → Monitor and limit spending per request/session
Layer 5: Behavioral Guardrails → Prevent unwanted agent behaviors
```

### Implementation

```python
import time

class AgentGuardrails:
    """Comprehensive guardrail system for AI agents."""
    
    def __init__(self, config: dict):
        self.max_iterations = config.get("max_iterations", 10)
        self.max_cost_usd = config.get("max_cost_usd", 0.50)
        self.timeout_seconds = config.get("timeout_seconds", 120)
        self.require_confirmation = config.get("require_confirmation", [])
        self.blocked_tools = config.get("blocked_tools", [])
        self.start_time = time.time()
        self.iterations = 0
        self.cost_usd = 0.0
    
    def check_tool_call(self, tool_name: str, tool_args: dict) -> dict:
        """Validate a tool call before execution."""
        
        # Check iteration limit
        self.iterations += 1
        if self.iterations > self.max_iterations:
            return {"allowed": False, "reason": f"Max iterations ({self.max_iterations}) reached"}
        
        # Check timeout
        elapsed = time.time() - self.start_time
        if elapsed > self.timeout_seconds:
            return {"allowed": False, "reason": f"Timeout ({self.timeout_seconds}s) reached"}
        
        # Check cost
        if self.cost_usd > self.max_cost_usd:
            return {"allowed": False, "reason": f"Cost limit (${self.max_cost_usd}) exceeded"}
        
        # Check blocked tools
        if tool_name in self.blocked_tools:
            return {"allowed": False, "reason": f"Tool '{tool_name}' is blocked"}
        
        # Check if confirmation needed
        if tool_name in self.require_confirmation:
            return {"allowed": False, "reason": "confirmation_required", "tool": tool_name, "args": tool_args}
        
        # Check for dangerous patterns in args
        dangerous = self._check_dangerous_patterns(tool_args)
        if dangerous:
            return {"allowed": False, "reason": f"Blocked: {dangerous}"}
        
        return {"allowed": True}
    
    def _check_dangerous_patterns(self, args: dict) -> str | None:
        """Check tool arguments for dangerous patterns."""
        args_str = json.dumps(args).lower()
        
        dangerous_patterns = {
            "DROP TABLE": "SQL injection attempt",
            "DELETE FROM": "SQL deletion attempt",
            "rm -rf": "Dangerous shell command",
            "__import__": "Python injection attempt",
            "eval(": "Code injection attempt",
        }
        
        for pattern, description in dangerous_patterns.items():
            if pattern.lower() in args_str:
                return description
        
        return None
    
    def track_cost(self, model: str, input_tokens: int, output_tokens: int):
        """Track token costs."""
        costs = {
            "gpt-4o-mini": (0.15 / 1_000_000, 0.60 / 1_000_000),
            "gpt-4o": (2.50 / 1_000_000, 10.00 / 1_000_000),
            "claude-haiku": (0.25 / 1_000_000, 1.25 / 1_000_000),
        }
        
        if model in costs:
            in_cost, out_cost = costs[model]
            self.cost_usd += (input_tokens * in_cost) + (output_tokens * out_cost)
```

---

## AGENT DEBUGGING

### Common Agent Failures

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| Agent loops forever, calling same tool repeatedly | Tool returns non-informative output, agent doesn't know when to stop | Add explicit stop condition in system prompt, improve tool descriptions |
| Agent invents tool parameters | Tool schema is unclear or too flexible | Make parameters more constrained (enums, specific types, examples) |
| Agent ignores tools and tries to answer directly | System prompt doesn't emphasize using tools | Add "You MUST use tools to find information. Never guess." |
| Agent calls wrong tool | Tool descriptions overlap or are unclear | Differentiate descriptions, reduce tool count |
| Agent produces repetitive or generic output | Context window too small, or prompt is too vague | Increase context, make prompt more specific |
| Agent is slow | Too many iterations, expensive model, too much context | Add iteration limits, use cheaper model for routing, reduce context |
| Agent hallucinates facts | Not grounded in tools/data | Force agent to cite sources, add "If unsure, say you don't know" |

### Debugging Toolkit

```python
# Enable detailed agent logging
import logging

agent_logger = logging.getLogger("agent")
agent_logger.setLevel(logging.DEBUG)

class DebugAgentWrapper:
    """Wraps an agent to log every decision and tool call."""
    
    def __init__(self, agent):
        self.agent = agent
        self.trace = []
    
    def run(self, user_message: str) -> str:
        """Run agent with full trace logging."""
        self.trace = []
        
        self.trace.append({
            "step": "input",
            "message": user_message,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        result = self.agent.run(user_message)
        
        self.trace.append({
            "step": "output",
            "message": result,
            "timestamp": datetime.utcnow().isoformat(),
            "total_steps": len(self.trace),
        })
        
        return result
    
    def get_trace(self) -> list[dict]:
        """Return the full execution trace for debugging."""
        return self.trace
    
    def print_trace(self):
        """Pretty-print the agent trace."""
        for step in self.trace:
            print(f"[{step['timestamp']}] {step['step'].upper()}")
            if "message" in step:
                print(f"  {step['message'][:200]}...")
            if "tool" in step:
                print(f"  Tool: {step['tool']}({json.dumps(step['args'], indent=2)})")
            if "error" in step:
                print(f"  ERROR: {step['error']}")
            print()
```

---

## PRODUCTION CHECKLIST

### Before Deploying an Agent

- [ ] **Iteration limit** — Agent can't loop forever
- [ ] **Timeout** — Hard timeout on the entire agent run
- [ ] **Cost limit** — Per-request and per-session cost caps
- [ ] **Tool whitelist** — Only approved tools can be called
- [ ] **Input validation** — User input is sanitized before reaching the agent
- [ ] **Output validation** — Agent output is checked for PII, injection, etc.
- [ ] **Error handling** — Every tool call has try/except
- [ ] **Logging** — Every decision, tool call, and error is logged
- [ ] **Fallback** — If agent fails, return a helpful message (not an error)
- [ ] **Testing** — Tested with 20+ real user inputs, including edge cases
- [ ] **Monitoring** — Track success rate, latency, cost, and user satisfaction
- [ ] **Rate limiting** — Per-user and per-API-key rate limits
- [ ] **Human-in-the-loop** — Dangerous operations require confirmation
- [ ] **Graceful degradation** — If the LLM API is down, show cached or static response
