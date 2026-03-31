# .NET AI Service Template

A production-ready ASP.NET Core minimal API for integrating with Claude.

## Features

- Minimal API with built-in Swagger documentation
- Direct HTTP calls to Anthropic API (no SDK dependency)
- Automatic cost estimation for each request
- Comprehensive error handling
- Token usage tracking

## Quick Start

```bash
# 1. Copy this template
cp -r templates/dotnet-ai-service/ my-ai-service/

# 2. Configure environment
cp .env.example .env
# Edit .env with your Anthropic API key

# 3. Run the service
cd my-ai-service
dotnet run

# 4. Open Swagger UI at http://localhost:5000/swagger
```

## Project Structure

```
dotnet-ai-service/
├── src/
│   └── Api/
│       ├── Program.cs              # API setup with DI
│       ├── Services/
│       │   └── LlmService.cs        # Anthropic API client (HTTP)
│       ├── Models/
│       │   ├── ChatRequest.cs       # Request DTO
│       │   └── ChatResponse.cs      # Response with tokens/cost
│       └── appsettings.json         # Configuration
├── dotnet-ai-service.csproj
├── .env.example
└── README.md
```

## Example Request

```json
POST /api/chat
{
  "messages": [
    { "role": "user", "content": "Hello, Claude!" }
  ],
  "maxTokens": 1024,
  "temperature": 0.7
}
```

## Example Response

```json
{
  "content": "Hello! How can I help you today?",
  "model": "claude-sonnet-4-20250514",
  "tokensUsed": {
    "input": 10,
    "output": 20,
    "total": 30
  },
  "costEstimate": 0.00033
}
```

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key | *required* |

## Tech Stack

- **.NET 9.0** - Latest LTS
- **ASP.NET Core Minimal APIs** - Lightweight REST API
- **Swashbuckle** - OpenAPI/Swagger generation
- **System.Text.Json** - JSON serialization

## Model Used

Claude Sonnet 4.6 (`claude-sonnet-4-20250514`)

## Pricing Estimate

Returns estimated cost per request based on:
- Input: $3.00 per 1M tokens
- Output: $15.00 per 1M tokens
