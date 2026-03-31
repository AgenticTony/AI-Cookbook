---
name: claude-code-setup
description: Sets up a project with Claude Code configuration including CLAUDE.md, rules, skills, hooks, and memory. Use when initializing Claude Code for a new project, configuring hooks, setting up memory, or structuring the .claude directory.
---

# Claude Code Project Setup

Configures a project with proper `.claude/` directory structure for Claude Code.

## Trigger Phrases

- "set up claude code"
- "configure .claude directory"
- "create claude rules"
- "add claude hooks"
- "claude code project structure"

## CLAUDE.md Hierarchy

Claude Code loads CLAUDE.md from 4 locations (highest to lowest priority):

1. **Enterprise**: `~/.claude/CLAUDE.md` — Org-wide standards, guardrails
2. **Project**: `<project>/.claude/CLAUDE.md` — Project-specific conventions
3. **User**: `<project>/.claude/local/<username>.md` — User preferences
4. **Local**: `<project>/.claude/local.md` — Machine-specific config (API keys, paths)

**Best practice**: Keep project CLAUDE.md under 200 lines. Reference `@docs/` files for detailed patterns.

## Rules Structure

Rules auto-trigger based on file operations via `paths` frontmatter:

```yaml
---
name: security-rule
description: Validates code for security issues
paths:
  include:
    - "**/*.py"
    - "**/*.ts"
  exclude:
    - "**/test_*.py"
    - "**/*.test.ts"
alwaysApply: false
---

# Security Rule

Check for:
- SQL injection in user input handling
- API key exposure
- Unsafe eval()
```

- `include`/`exclude`: Glob patterns for auto-triggering
- `alwaysApply: true`: Rule applies even outside matched paths

## Hooks

Hooks execute at specific events. Configure in `settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "name": "confirm-destructive",
        "command": "node .claude/hooks/confirm-destructive.js",
        "when": {
          "tool": "Bash",
          "content": "rm -rf|git reset|force"
        }
      }
    ],
    "PostToolUse": [
      {
        "name": "log-changes",
        "command": "python .claude/hooks/log-changes.py"
      }
    ],
    "SessionStart": [
      {
        "name": "load-context",
        "command": "bash .claude/hooks/session-start.sh"
      }
    ]
  }
}
```

**Hook patterns**:
- **PreToolUse**: Validation, guardrails (returns `{ allowed: boolean, message?: string }`)
- **PostToolUse**: Logging, notifications
- **SessionStart**: Context injection, environment checks

## Skills

Skills are reusable prompts invoked via `/command` or auto-loaded.

```yaml
---
name: my-skill
description: Does something useful. Use when X, Y, or Z.
---

# My Skill

Instructions here.
```

- **3rd person description**: "Use when..." describes when Claude should load it
- **Progressive disclosure**: Overview first, details later
- **Reference @docs/****: Don't duplicate existing knowledge

## Subagent Selection

Choose subagent type based on task:

| Subagent | Best For | Tools |
|----------|----------|-------|
| **Plan** | Implementation planning, architectural decisions | All except write/edit |
| **Explore** | Codebase search, pattern discovery | Read, search tools only |
| **General-purpose** | Writing code, running tests | All tools |

When in doubt: Plan for multi-step implementation, Explore for codebase questions.

## Settings Configuration

Project-specific settings in `.claude/settings.json`:

```json
{
  "permissions": {
    "default": "allow",
    "Bash": "ask"
  },
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/allowed/path"]
    }
  }
}
```

**Permissions levels**: `allow`, `deny`, `ask`

## MCP Servers

**Project-scoped** (`.mcp.json`): Available only in this project
```json
{
  "mcpServers": {
    "project-db": {
      "command": "python",
      "args": [".claude/mcp/db-server.py"]
    }
  }
}
```

**User-scoped** (`~/.claude/settings.json`): Available everywhere

Prefer project-scoped for project-specific tools (database, API access).

## Memory System

Claude stores persistent context at `/Users/anthonyforan/.claude/memory/`:

**Memory types**:
- **user**: Role, preferences, expertise
- **feedback**: Approaches to repeat/avoid
- **project**: Goals, deadlines, initiatives
- **reference**: External systems (Linear, Grafana)

Use `Write` tool to save memory. Use `MEMORY.md` as an index.

## Quick Template

```bash
.claude/
├── CLAUDE.md              # Project conventions
├── settings.json          # Permissions, MCP servers
├── .mcp.json             # Project-scoped MCP
├── rules/
│   └── *.md              # Auto-triggering rules
├── skills/
│   └── */
│       └── SKILL.md      # Reusable prompts
├── hooks/
│   ├── pre-tool-use.js   # PreToolUse hooks
│   └── session-start.sh  # SessionStart hooks
└── local/
    └── <username>.md     # User preferences
```

## References

- Claude Code docs: https://code.anthropic.com/
- @docs/AI-ENGINEER.md — AI engineering patterns
