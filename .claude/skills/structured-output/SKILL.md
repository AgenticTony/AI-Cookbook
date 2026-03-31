---
name: structured-output
description: Designs schemas and patterns for reliable structured output from LLMs. Use when needing JSON responses, typed data extraction, form filling, classification, or any scenario requiring deterministic LLM output format.
---

# Structured Output Patterns

Designs schemas and patterns for reliable LLM structured output.

## Trigger Phrases

- "extract structured data"
- "get json from llm"
- "parse llm response"
- "validate output"
- "schema for llm"

## Anthropic: Tool Use Extraction

The most reliable pattern: define a tool, force the model to call it.

```python
from anthropic import Anthropic

client = Anthropic()

response = client.messages.create(
    model="claude-sonnet-4.6",
    messages=[{"role": "user", "content": "Extract: Company X raised $5M at $20M valuation"}],
    tools=[{
        "name": "extract_funding",
        "description": "Extract funding announcement data",
        "input_schema": {
            "type": "object",
            "properties": {
                "company": {"type": "string"},
                "amount": {
                    "type": "number",
                    "description": "Funding amount in millions USD"
                },
                "valuation": {
                    "type": "number",
                    "description": "Valuation in millions USD"
                }
            },
            "required": ["company", "amount", "valuation"]
        }
    }],
    tool_choice={"type": "tool", "name": "extract_funding"}
)

# Tool call contains the structured data
tool_call = response.content[1]
extracted = tool_call.input  # {"company": "Company X", "amount": 5, "valuation": 20}
```

**Why this works**: The model MUST call the tool, guaranteeing schema compliance.

## Anthropic XML Tagging

For semi-structured output when you don't need strict schema validation:

```python
response = client.messages.create(
    model="claude-sonnet-4.6",
    messages=[{
        "role": "user",
        "content": """Extract the following. Output within <data> tags.

Company: Acme Corp
Founded: 2015
Employees: 500"""
    }],
    system="Output must be wrapped in <data>...</data> tags as JSON."
)

# Parse XML tags from response.content
```

**Use when**: Output format is important but exact schema isn't critical.

## Vercel AI SDK v6: Output.object()

```typescript
import { generateText } from 'ai';
import { anthropic } from '@ai-sdk/anthropic';

const { object } = await generateText({
  model: anthropic('claude-sonnet-4.6'),
  schema: z.object({
    company: z.string(),
    amount: z.number(),
    valuation: z.number().optional()
  }),
  schemaName: 'FundingData',
  schemaDescription: 'Funding announcement data',
  prompt: 'Extract: Company X raised $5M at $20M valuation'
});

// object: { company: "Company X", amount: 5, valuation: 20 }
```

**Note**: `generateObject` was deprecated in v6. Use `generateText` with `Output.object()`.

## Validation Patterns

**Pydantic** (Python):
```python
from pydantic import BaseModel, Field, validator

class FundingData(BaseModel):
    company: str
    amount: float = Field(gt=0, description="Amount in millions USD")
    valuation: float | None = Field(None, gt=0)

    @validator('company')
    def company_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('Company cannot be empty')
        return v

# Validate LLM output
data = FundingData.model_validate_json(llm_output)
```

**Zod** (TypeScript):
```typescript
import { z } from 'zod';

const FundingSchema = z.object({
  company: z.string().min(1),
  amount: z.number().positive(),
  valuation: z.number().positive().optional()
});

const result = FundingSchema.parse(JSON.parse(llmOutput));
```

## Retry Patterns

When output doesn't match schema, retry with error feedback:

```python
def extract_with_retry(prompt, schema, max_retries=3):
    for attempt in range(max_retries):
        response = call_llm(prompt)
        try:
            return schema.model_validate_json(response)
        except ValidationError as e:
            prompt = f"""Previous attempt failed validation:
{e}

Try again. Original request: {prompt}"""
    raise MaxRetriesExceeded()
```

**Include validation errors** in the retry prompt — the model can fix specific issues.

## Common Pitfalls

| Pitfall | Solution |
|---------|----------|
| Ambiguous field names (`data`, `result`) | Use descriptive names (`company_name`, `funding_amount`) |
| Missing constraints | Add `minLength`, `pattern`, `enum` to schema |
| Overly complex schemas | Flatten nested objects, extract separately |
| Forgetting optional fields | Mark truly optional fields in schema |
| No descriptions | Add `description` to guide the model |

## Schema Design Tips

1. **Be explicit**: Add descriptions to each property
2. **Use enums** for known values: `type: ["seed", "series_a", "series_b"]`
3. **Nest strategically**: Related fields in objects, unrelated at top level
4. **Version schemas**: Add `$schema` or `version` field for evolution

## Model Selection

See @docs/AI-ENGINEER.md for model selection guidance.

- **Claude Sonnet 4.6**: Best balance of cost and structured output accuracy
- **Claude Opus 4.6**: Use for complex nested schemas or critical extraction
- **GPT-4o**: Good alternative for tool use extraction

## Quick Reference

| Pattern | Complexity | Reliability | Best For |
|---------|------------|-------------|----------|
| Tool use extraction | Medium | Highest | Strict schema compliance |
| XML tagging | Low | High | Semi-structured data |
| AI SDK Output.object() | Low | High | TypeScript apps |
| Text → parse | Low | Medium | Simple formats, tolerant |
