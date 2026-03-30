---
paths:
  - "**/*.cs"
  - "**/*.csproj"
---

# .NET AI Engineering Rules

When writing C#/.NET code for AI/ML applications, follow these conventions:

## Structure
- Use ASP.NET Core 8+ minimal APIs or controllers
- Organize into: `Services/` (LLM, caching, prompts), `Models/` (DTOs), `Endpoints/` (route handlers), `Configuration/` (settings)
- Use `Options` pattern for strongly-typed configuration (`IOptions<T>`)
- Use dependency injection throughout

## Error Handling
- Implement `IExceptionHandler` for global error handling
- Never expose stack traces in API responses
- Use `Polly` for retry policies on external API calls
- Return `ProblemDetails` for error responses

## LLM Integration
- Use `Azure.AI.OpenAI` SDK for Azure OpenAI
- Use the `ChatClient` abstraction (not the legacy `OpenAIClient`)
- Track `ChatTokenUsage` for every completion call
- Calculate and log cost per request

## API Design
- Use proper HTTP status codes (200, 400, 401, 429, 500, 503)
- Validate inputs with Data Annotations or FluentValidation
- Return structured responses with metadata
- Implement rate limiting middleware

## Security
- Secrets in Azure Key Vault or environment variables
- Use `[Authorize]` attributes on protected endpoints
- Sanitize LLM inputs and validate outputs
- Never log API keys, PII, or raw LLM output

See @docs/AI-ENGINEER.md for complete patterns and @docs/AI-SAFETY.md for security details.
