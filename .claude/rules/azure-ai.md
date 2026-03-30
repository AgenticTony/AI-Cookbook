---
paths:
  - "**/*.cs"
  - "**/*.py"
  - "**/appsettings*.json"
  - "**/azure*.py"
  - "**/*azure*.bicep"
---

# Azure AI Engineering Rules

When building AI applications on Azure:

## Azure OpenAI Service
- Use `Azure.AI.OpenAI` SDK (v2+), not the REST API directly
- Use `AzureOpenAIClient` for the top-level client, then `GetChatClient(model)` for chat
- Always use `ChatCompletionsOptions` with explicit `MaxOutputTokenCount` (never unbounded)
- Use `AoaiResponseFormat.ForJson()` for structured JSON output
- Configure content filtering through the Azure portal (not in code)
- Use PTU (Provisioned Throughput Units) for production to avoid rate limits

## Azure AI Search (formerly Cognitive Search)
- Use `Azure.Search.Documents` SDK v11+
- Use hybrid search: combine `SemanticSearch` + `VectorSearch` in the same query
- Use the `semantic-reranker` for better relevance (built-in, no extra cost)
- Configure analyzers per field (e.g., `en.microsoft` for English, `sv.microsoft` for Swedish)
- Use `SearchIndexingBufferedSender` for efficient bulk indexing
- Set up scoring profiles for weighted field relevance

## Key Vault for Secrets
- Store all API keys, connection strings, and credentials in Azure Key Vault
- Use `Azure.Extensions.AspNetCore.Configuration.Secrets` in ASP.NET Core
- Use `azure-identity` `DefaultAzureCredential` (handles local dev + managed identity)
- Never check secrets into source control

## Deployment
- Use Azure Container Apps (not App Service) for AI services — auto-scaling, cheaper
- Use Azure Functions for event-driven AI workloads (webhooks, queue processing)
- Use Application Insights for monitoring (log prompts, tokens, latency, errors — no PII)
- Use `@azure/monitor-opentelemetry` for Python or `Azure.Monitor.OpenTelemetry` for .NET

## Cost Management
- Set spending alerts on your Azure subscription
- Use F0 (free) tiers during development where available
- Monitor token usage per deployment with Application Insights
- Use `gpt-4o-mini` (or `gpt-35-turbo`) for non-critical workloads

## Configuration
- Use `appsettings.json` + `appsettings.Development.json` (never commit prod secrets)
- Use Azure App Configuration for centralized feature flags and settings
- Use managed identity in production (no connection strings needed)

See @docs/AZURE-AI.md for deep-dive patterns and architecture examples.
