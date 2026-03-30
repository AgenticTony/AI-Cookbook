# .NET AI Service Template

> ASP.NET Core + Azure OpenAI + PostgreSQL — Production-ready AI service in C#.

## Stack

- **API:** ASP.NET Core 8 with minimal APIs
- **LLM:** Azure OpenAI (GPT-4o-mini default, configurable)
- **Database:** PostgreSQL + Entity Framework Core
- **Vector Search:** pgvector
- **Caching:** Redis (optional)
- **Deployment:** Docker + Docker Compose

## Quick Start

```bash
# 1. Copy this template
cp -r templates/dotnet-ai-service/ my-ai-project/

# 2. Install .NET 8 SDK (if needed)
dotnet --version

# 3. Restore dependencies
cd my-ai-project
dotnet restore

# 4. Configure environment
cp .env.example .env
# Edit .env with your Azure OpenAI credentials

# 5. Run with Docker Compose
docker-compose up -d

# 6. Test the API
curl http://localhost:8080/health
```

## Project Structure

```
dotnet-ai-service/
├── src/
│   ├── Api/                          # ASP.NET Core API project
│   │   ├── Program.cs                # App entry point & DI setup
│   │   ├── appsettings.json          # Configuration
│   │   ├── Endpoints/
│   │   │   ├── ChatEndpoints.cs      # /v1/chat endpoint
│   │   │   └── HealthEndpoints.cs    # Health checks
│   │   ├── Models/
│   │   │   ├── ChatRequest.cs        # Request DTOs
│   │   │   ├── ChatResponse.cs       # Response DTOs
│   │   │   └── CostTracking.cs       # Token & cost models
│   │   ├── Services/
│   │   │   ├── LlmService.cs         # Azure OpenAI client wrapper
│   │   │   ├── PromptService.cs      # Prompt template management
│   │   │   └── CacheService.cs       # Redis caching layer
│   │   ├── Middleware/
│   │   │   ├── RateLimitMiddleware.cs # Rate limiting
│   │   │   └── ExceptionMiddleware.cs # Global error handling
│   │   └── Configuration/
│   │       └── LlmSettings.cs        # Strongly-typed config
│   └── Core/                         # Domain models & interfaces
│       ├── Entities/
│       │   └── Conversation.cs        # EF Core entity
│       ├── Data/
│       │   └── AppDbContext.cs        # Database context
│       └── Interfaces/
│           ├── ILlmService.cs
│           └── IPromptService.cs
├── tests/
│   ├── ChatEndpointTests.cs
│   └── PromptServiceTests.cs
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Key Implementation

### LLM Service with Resilience

```csharp
// src/Api/Services/LlmService.cs
using Azure;
using Azure.AI.OpenAI;
using Microsoft.Extensions.Options;

public class LlmService : ILlmService
{
    private readonly AzureOpenAIClient _client;
    private readonly LlmSettings _settings;
    private readonly ILogger<LlmService> _logger;
    
    public LlmService(
        AzureOpenAIClient client,
        IOptions<LlmSettings> settings,
        ILogger<LlmService> logger)
    {
        _client = client;
        _settings = settings.Value;
        _logger = logger;
    }
    
    public async Task<ChatResponse> CompleteAsync(
        string userMessage,
        string? systemPrompt = null,
        string model = null,
        float temperature = 0.0f,
        int maxTokens = 1000)
    {
        var sw = System.Diagnostics.Stopwatch.StartNew();
        
        try
        {
            var chatClient = _client.GetChatClient(model ?? _settings.DefaultModel);
            
            var messages = new List<ChatMessage>();
            
            if (!string.IsNullOrEmpty(systemPrompt))
                messages.Add(new SystemChatMessage(systemPrompt));
            
            messages.Add(new UserChatMessage(userMessage));
            
            var options = new ChatCompletionOptions
            {
                Temperature = temperature,
                MaxOutputTokenCount = maxTokens,
            };
            
            var response = await chatClient.CompleteChatAsync(messages, options);
            var choice = response.Value;
            
            sw.Stop();
            var usage = choice.Usage;
            
            return new ChatResponse
            {
                Content = choice.Content[0].Text,
                Model = model ?? _settings.DefaultModel,
                InputTokens = usage.InputTokenCount,
                OutputTokens = usage.OutputTokenCount,
                TotalTokens = usage.TotalTokenCount,
                LatencyMs = sw.ElapsedMilliseconds,
                CostUsd = CalculateCost(usage, model ?? _settings.DefaultModel),
            };
        }
        catch (RequestFailedException ex) when (ex.Status == 429)
        {
            _logger.LogWarning(ex, "Rate limited by Azure OpenAI");
            throw new InvalidOperationException("Rate limited. Please retry.", ex);
        }
        catch (RequestFailedException ex)
        {
            _logger.LogError(ex, "Azure OpenAI error: {Status}", ex.Status);
            throw;
        }
    }
    
    private decimal CalculateCost(ChatTokenUsage usage, string model)
    {
        // Cost per 1M tokens — update with current Azure pricing
        var costs = new Dictionary<string, (decimal Input, decimal Output)>
        {
            ["gpt-4o-mini"] = (0.150m, 0.600m),
            ["gpt-4o"] = (2.500m, 10.000m),
            ["gpt-4"] = (30.000m, 60.000m),
        };
        
        if (!costs.TryGetValue(model, out var rates))
            return 0;
        
        return (usage.InputTokenCount * rates.Input / 1_000_000m) 
             + (usage.OutputTokenCount * rates.Output / 1_000_000m);
    }
}
```

### Configuration

```csharp
// src/Api/Configuration/LlmSettings.cs
public class LlmSettings
{
    public const string SectionName = "Llm";
    
    public string Endpoint { get; set; } = "";
    public string ApiKey { get; set; } = "";
    public string DefaultModel { get; set; } = "gpt-4o-mini";
    public string FallbackModel { get; set; } = "gpt-4o-mini";
    public int MaxTokensPerRequest { get; set; } = 1000;
    public decimal MaxCostPerRequestUsd { get; set; } = 0.10m;
    public int RateLimitPerMinute { get; set; } = 60;
}
```

### appsettings.json

```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "Llm": {
    "Endpoint": "https://your-resource.openai.azure.com/",
    "DefaultModel": "gpt-4o-mini",
    "MaxTokensPerRequest": 1000,
    "MaxCostPerRequestUsd": 0.10,
    "RateLimitPerMinute": 60
  },
  "ConnectionStrings": {
    "Default": "Host=localhost;Database=ai_service;Username=postgres;Password=postgres"
  },
  "Redis": {
    "Url": "localhost:6379"
  }
}
```

## Environment Variables

```env
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here

# Database
POSTGRES_PASSWORD=your-db-password

# Redis (optional)
REDIS_URL=localhost:6379

# Security
API_KEY=your-api-key-here
RATE_LIMIT_PER_MINUTE=60
MAX_COST_PER_REQUEST_USD=0.10
```
