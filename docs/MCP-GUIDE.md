# MCP (Model Context Protocol) Guide

> **Version:** 1.0
> **Scope:** MCP server development, tool building, client configuration, security, best practices

---

## What is MCP?

MCP is an open standard for connecting AI models to external data sources and tools. It's like USB for AI — a universal protocol that lets any AI client talk to any tool server.

**Key concepts:**
- **MCP Server** — Exposes tools, resources, and prompts
- **MCP Client** — Claude Desktop, Claude Code, or custom app
- **Tools** — Functions the AI can call (like API endpoints)
- **Resources** — Data the AI can read (like files, database records)
- **Prompts** — Reusable prompt templates

---

## MCP Server Types

| Type | Transport | Use Case |
|------|-----------|----------|
| **stdio** | stdin/stdout | Local tools, Claude Desktop, Claude Code |
| **SSE** | Server-Sent Events | Remote servers, web-based |
| **HTTP+SSE** | HTTP with SSE streaming | Production remote servers |

**Use stdio for:** Local development, Claude Desktop/Code integrations, tools running on the same machine

**Use SSE/HTTP+SSE for:** Shared team servers, remote data sources, production deployments

---

## MCP Server Development (Python)

### Installation

```bash
pip install mcp
```

### Minimal Server

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("my-tools")

@mcp.tool()
def search_database(query: str, category: str = None) -> list[dict]:
    """Search the product database. Returns up to 10 products with name, price, and availability.
    
    Args:
        query: Product name or keyword to search for
        category: Optional filter (electronics, clothing, food, home)
    """
    # Your database query logic here
    results = db.search(query, category=category, limit=10)
    return [
        {"name": r.name, "price": r.price, "available": r.in_stock}
        for r in results
    ]

@mcp.tool()
def get_weather(location: str) -> dict:
    """Get current weather for a location.
    
    Args:
        location: City name (e.g., "Malmö, Sweden")
    """
    import httpx
    response = httpx.get(
        "https://wttr.in/" + location,
        params={"format": "j1"},
    )
    data = response.json()
    return {
        "temperature_c": data["current_condition"][0]["temp_C"],
        "description": data["current_condition"][0]["weatherDesc"][0]["value"],
        "humidity": data["current_condition"][0]["humidity"],
    }

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

### Server with Resources

```python
@mcp.resource("docs://{doc_id}")
def read_document(doc_id: str) -> str:
    """Read a document from the knowledge base."""
    content = db.get_document(doc_id)
    if not content:
        raise ValueError(f"Document {doc_id} not found")
    return content

@mcp.resource("config://settings")
def get_settings() -> dict:
    """Get current configuration settings."""
    return {
        "model": "gpt-4o-mini",
        "max_tokens": 1000,
        "rate_limit": 60,
    }
```

### Server with Prompts

```python
@mcp.prompt()
def code_review(file_path: str) -> str:
    """Generate a code review prompt for a file."""
    return f"""Review the code in {file_path} for:
1. Security vulnerabilities
2. Performance issues
3. Code style and readability
4. Error handling
5. Test coverage gaps

Provide specific, actionable suggestions."""
```

---

## MCP Server Development (TypeScript)

### Installation

```bash
npm install @modelcontextprotocol/sdk zod
```

### Minimal Server

```typescript
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

const server = new McpServer({
  name: "my-tools",
  version: "1.0.0",
});

server.tool(
  "search_database",
  "Search the product database for products matching a query",
  {
    query: z.string().describe("Product name or keyword"),
    category: z.enum(["electronics", "clothing", "food", "home"]).optional(),
  },
  async ({ query, category }) => {
    const results = await db.search(query, { category, limit: 10 });
    return {
      content: results.map(r => ({
        type: "text" as const,
        text: `${r.name}: $${r.price} (${r.inStock ? "In stock" : "Out of stock"})`,
      })),
    };
  }
);

const transport = new StdioServerTransport();
await server.connect(transport);
```

---

## Client Configuration

### Claude Desktop

Edit `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):

```json
{
  "mcpServers": {
    "my-tools": {
      "command": "python",
      "args": ["/path/to/my_server.py"],
      "env": {
        "API_KEY": "your-api-key"
      }
    },
    "remote-server": {
      "url": "https://my-server.example.com/sse"
    }
  }
}
```

### Claude Code

Create `.mcp.json` in your project root:

```json
{
  "mcpServers": {
    "my-tools": {
      "command": "python",
      "args": ["./tools/mcp_server.py"]
    }
  }
}
```

---

## Tool Design Best Practices

### Good Tool Design

```python
@mcp.tool()
def create_jira_ticket(
    summary: str,
    description: str,
    priority: str,  # "critical", "high", "medium", "low"
    assignee: str,
) -> dict:
    """Create a Jira ticket with the given details.
    
    Args:
        summary: Brief ticket summary (max 200 chars)
        description: Detailed description of the issue or feature
        priority: Priority level (critical, high, medium, low)
        assignee: Username of the person to assign the ticket to
    """
```

**Why this is good:**
- Clear, specific description
- Constrained parameters (enum for priority)
- Length constraint on summary (max 200 chars)
- Returns structured data

### Anti-Patterns

```python
# ❌ BAD: Too vague
@mcp.tool()
def do_thing(data: str) -> str:
    """Do a thing with some data."""

# ❌ BAD: Too many responsibilities
@mcp.tool()
def manage_project(action: str, ...10 more params...) -> dict:
    """Create, update, delete, list, and archive projects."""

# ❌ BAD: No constraints
@mcp.tool()
def query_database(sql: str) -> dict:
    """Run a SQL query on the database."""  # DANGEROUS
```

---

## MCP Security

### Input Validation
- Validate all tool inputs (types, lengths, formats)
- Use Pydantic/zod schemas for validation
- Truncate long inputs

### Rate Limiting
```python
from functools import wraps
import time

def rate_limit(max_calls: int = 60, window_seconds: int = 60):
    calls = []
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            calls[:] = [t for t in calls if now - t < window_seconds]
            if len(calls) >= max_calls:
                raise Exception("Rate limit exceeded")
            calls.append(now)
            return func(*args, **kwargs)
        return wrapper
    return decorator

@mcp.tool()
@rate_limit(max_calls=30, window_seconds=60)
def expensive_tool(query: str) -> dict:
    """Rate-limited tool for expensive operations."""
```

### Data Access Control
- Never expose admin operations as tools
- Scope data access per user (if multi-user)
- Don't expose raw database queries
- Mask PII in tool responses

### Logging
```python
import logging

logger = logging.getLogger("mcp-server")

# Log tool calls (without sensitive data)
@mcp.tool()
def sensitive_tool(api_key: str) -> dict:
    """Tool that handles sensitive data."""
    logger.info(f"sensitive_tool called, api_key=***{api_key[-4:]}")
    # ... implementation
```

---

## Common MCP Integrations

| Integration | What It Does |
|-------------|-------------|
| **GitHub** | Create issues, PRs, search code, manage repos |
| **Jira** | Create/ticket/update/search tickets |
| **Slack** | Send messages, search channels, manage channels |
| **Database** | Query tables, schema inspection (read-only) |
| **File system** | Read/write files, search, glob patterns |
| **Web search** | Search the web, fetch pages |
| **Google Drive** | Read/write docs, sheets, search |
| **Notion** | Read/write pages, databases, search |
| **Puppeteer** | Browser automation, screenshots, scraping |
