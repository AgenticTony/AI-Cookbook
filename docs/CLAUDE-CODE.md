# Claude Code Best Practices

> **Version:** 1.0
> **Purpose:** Expert knowledge for configuring and using Claude Code effectively
> **Scope:** CLAUDE.md, rules, skills, hooks, subagents, MCP, settings, memory

---

## CLAUDE.md Memory System

Four-level hierarchy (highest wins on conflict):

| Level | Location | Scope | Use For |
|-------|----------|-------|---------|
| Enterprise | Admin-managed | All org users | Security policies, compliance |
| Project | `.claude/CLAUDE.md` | Everyone on project | Project conventions, architecture |
| User | `~/.claude/CLAUDE.md` | You across all projects | Personal preferences |
| Local | `.claude/CLAUDE.local.md` | You on this project | Local overrides |

### Writing effective CLAUDE.md

- **Be concise.** Claude is smart — only add what it doesn't know
- **Use `@path/to/file` imports** to reference docs (5-hop recursive depth)
- **Keep under 200 lines** — put details in rules/ and skills/
- **State conventions, not explanations** — "Use async/await for all I/O" not "You should use async/await because..."

```markdown
# Project Name

> One-line description

## Conventions
- Python 3.12+, async everywhere
- Tests required for all new endpoints
- API keys in .env only

## Architecture
- See @docs/ARCHITECTURE.md for system design
- See @docs/API.md for endpoint reference

## Skills
- `/ai-architect` — Design AI systems
- `/rag-setup` — Build RAG pipelines
```

---

## Rules

Rules auto-trigger when matching files are opened or edited.

### Structure

```yaml
---
paths:
  - "**/*.py"
  - "**/requirements*.txt"
---

# Rule content here
```

### Effective rules

- **Match specific file patterns** — `**/*.py` for Python, `**/*.tsx` for React
- **Keep under 100 lines** — rules share context with everything else
- **State conventions, not tutorials** — "Use pydantic-settings for config" not "Pydantic is a library that..."
- **One rule per concern** — don't mix security + testing in one file

---

## Skills

Skills are model-invoked (Claude decides when to use them), not user-invoked.

### Structure

```
skill-name/
├── SKILL.md              # Main instructions (loaded when triggered)
├── reference.md          # Additional details (loaded as needed)
└── examples.md           # Examples (loaded as needed)
```

### SKILL.md frontmatter

```yaml
---
name: skill-name                    # Max 64 chars, lowercase + hyphens
description: Description here        # Max 1024 chars, 3rd person, include trigger terms
---
```

### Writing effective skills

- **Description is critical** — Claude uses it to choose from 100+ skills. Include both what it does AND when to use it
- **3rd person only** — "Generates architectures" not "I will generate architectures"
- **Under 500 lines** in SKILL.md body — use progressive disclosure for more
- **Reference files with `[file.md](file.md)`** — Claude reads on demand
- **Keep references one level deep** — avoid nested file references

---

## Hooks

Hooks run shell commands on tool events. Configured in `.claude/settings.json`.

### Hook events

| Event | When | Use For |
|-------|------|---------|
| `PreToolUse` | Before a tool runs | Validation, blocking dangerous ops |
| `PostToolUse` | After a tool runs | Logging, auto-formatting |
| `SessionStart` | Session begins | Context injection, environment setup |
| `UserPromptSubmit` | User sends message | Prompt augmentation |
| `Stop` | Agent finishes | Cleanup, summaries |
| `Notification` | Notification sent | Custom notifications |

### Hook configuration

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "node scripts/validate-edit.js"
          }
        ]
      }
    ]
  }
}
```

### Exit codes

- **0** — Success, continue
- **2** — Block the tool call

---

## Subagents

Specialized AI assistants with separate context windows.

### Built-in types

| Type | Model | Tools | Use For |
|------|-------|-------|---------|
| General-purpose | Sonnet | All | Complex multi-step tasks |
| Plan | Sonnet | Read-only | Architecture, implementation planning |
| Explore | Haiku | Read-only | Fast codebase search, research |

### Custom subagents

Place in `.claude/agents/` or `~/.claude/agents/`:

```yaml
---
name: security-reviewer
model: sonnet
allowed-tools:
  - Read
  - Grep
  - Glob
---

You are a security specialist. Review code for vulnerabilities following OWASP Top 10.
```

---

## MCP (Model Context Protocol)

Connect external tools and data sources to Claude Code.

### Configuration scopes

| Scope | File | Use For |
|-------|------|---------|
| Project | `.mcp.json` | Team-shared tools |
| User | `~/.claude/mcp.json` | Personal tools |

### Add MCP servers

```bash
# Remote server (HTTP)
claude mcp add --transport http my-server https://api.example.com/mcp

# Local server (stdio)
claude mcp add my-local-server -- npx my-mcp-server

# From npm package
claude mcp add my-server -- npx @my-org/mcp-server
```

---

## Settings

Five levels of precedence (highest wins):

1. Enterprise (admin-managed)
2. CLI arguments
3. Local project (`.claude/settings.local.json`)
4. Shared project (`.claude/settings.json`)
5. User (`~/.claude/settings.json`)

### Permission patterns

```json
{
  "permissions": {
    "allow": [
      "Bash(git *)",
      "Bash(npm test*)",
      "Read",
      "Edit"
    ],
    "deny": [
      "Bash(rm -rf*)",
      "Edit(.env)"
    ]
  }
}
```

---

## Tips for Daily Use

### Memory management
- Use `#` to quickly add memory: `# Always use pnpm, not npm`
- Use `/memory` to edit CLAUDE.md
- Put project-specific knowledge in project CLAUDE.md, not user CLAUDE.md

### Effective prompting
- Be specific about what you want, not how to do it
- Use `@file.ts` to point Claude at relevant files
- Let Claude use skills autonomously — don't force specific approaches

### Performance
- Use Haiku subagents for search tasks (cheaper, faster)
- Use Sonnet for implementation work
- Keep CLAUDE.md concise — every line loads every session
- Use rules with `paths:` to scope context to relevant files only
