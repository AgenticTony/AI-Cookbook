# Azure AI Deep Dive

> **Version:** 1.0
> **Scope:** Azure OpenAI Service, AI Search, Cognitive Services, deployment patterns, cost optimization

---

## Azure OpenAI Service

### SDK Setup

```python
from azure.core.credentials import AzureKeyCredential
from azure.ai.openai import AzureOpenAI

# Standard setup
client = AzureOpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version="2024-12-01-preview",
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
)

chat = client.get_chat_completions()
```

```csharp
// .NET setup
using Azure;
using Azure.AI.OpenAI;

var client = new AzureOpenAIClient(
    new Uri(endpoint),
    new AzureKeyCredential(apiKey));
    
var chatClient = client.GetChatClient("gpt-4o-mini");
```

### Model Deployment Naming

Azure uses **deployment names** (not model IDs). Best practice:

| Deployment Name | Model | Purpose |
|----------------|-------|---------|
| `gpt4o-mini` | gpt-4o-mini | Default — classification, extraction, routing |
| `gpt4o` | gpt-4o | Quality — complex reasoning, code generation |
| `gpt4o-vision` | gpt-4o | Vision — image analysis |
| `text-embedding-3-small` | text-embedding-3-small | Embeddings |
| `text-embedding-3-large` | text-embedding-3-large | High-quality embeddings |

### Content Filtering

Azure has built-in content filtering (configurable per deployment):

- **Prompt filter** — Blocks harmful inputs
- **Completion filter** — Blocks harmful outputs
- **Custom categories** — Violence, Hate, Sexual, Self-harm (configurable thresholds)

Configure in Azure Portal → Your OpenAI resource → Content filters.

### PTU vs Pay-As-You-Go

| Factor | PTU (Provisioned) | Pay-As-You-Go |
|--------|-------------------|---------------|
| **Cost** | Monthly commitment, lower per-token | Per-token, no commitment |
| **Latency** | Predictable, low | Variable, can spike at peak |
| **Availability** | Guaranteed throughput | Shared capacity, can be throttled |
| **Best for** | Production workloads | Development, variable traffic |

**Recommendation:** PTU for production, PAYG for dev/staging.

---

## Azure AI Search (Vector Search)

### Setup

```python
from azure.search.documents import SearchClient
from azure.search.documents.models import (
    VectorizableTextQuery,
    SearchQueryType,
    VectorSearchOptions,
    SemanticSearchOptions,
    SemanticConfiguration,
    SemanticPrioritizedFields,
    SemanticField,
)

search_client = SearchClient(
    endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
    index_name="documents",
    credential=AzureKeyCredential(os.environ["AZURE_SEARCH_API_KEY"]),
)
```

### Hybrid Search (BM25 + Vector + Semantic Rerank)

```python
def hybrid_search(query: str, query_embedding: list[float], top_k: int = 5):
    """Azure AI Search with hybrid retrieval + semantic reranking."""
    
    vector_query = VectorizableTextQuery(
        text=query,
        k_nearest_neighbors=50,  # Get more candidates for reranking
        fields="embedding",
        exhaustive=True,
    )
    
    results = search_client.search(
        search_text=query,  # Keyword search (BM25)
        vector_queries=[vector_query],  # Vector search
        top=top_k,
        query_type=SearchQueryType.SEMANTIC,
        semantic_configuration_name="default",
        # Or use vector_search_options for more control:
        # vector_search_options=VectorSearchOptions(
        #     filters=...,
        #     reranker_options=...,
        # ),
    )
    
    return [
        {
            "content": doc["content"],
            "score": doc["@search.score"],
            "reranker_score": doc.get("@search.reranker_score"),
            "source": doc.get("source_path"),
        }
        for doc in results
    ]
```

### Index Creation

```python
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile,
    SemanticConfiguration,
    SemanticPrioritizedFields,
    SemanticField,
)

index = SearchIndex(
    name="documents",
    fields=[
        SimpleField(name="id", type=SearchFieldDataType.Key),
        SimpleField(name="source_path", type=SearchFieldDataType.String, filterable=True),
        SearchField(name="content", type=SearchFieldDataType.String, searchable=True),
        SearchField(
            name="embedding",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            vector_search_dimensions=1536,  # text-embedding-3-small
            vector_search_profile_name="default",
        ),
        SimpleField(name="chunk_metadata", type=SearchFieldDataType.String, searchable=True),
    ],
    vector_search=VectorSearch(
        algorithms=[HnswAlgorithmConfiguration(name="default-hnsw")],
        profiles=[VectorSearchProfile(name="default", algorithm_configuration_name="default-hnsw")],
    ),
    semantic_settings=SemanticSettings(
        configurations=[
            SemanticConfiguration(
                name="default",
                prioritized_fields=SemanticPrioritizedFields(
                    title_field=SemanticField(field_name="source_path"),
                    content_fields=[SemanticField(field_name="content")],
                ),
            )
        ]
    ),
)
```

---

## Common Azure AI Patterns

### Pattern 1: Chat + RAG (Most Common)

```
User → Azure Functions / Container Apps
         ↓
    Azure OpenAI (chat completion)
         ↓
    Azure AI Search (retrieve context)
         ↓
    Prompt: system + retrieved context + user message
         ↓
    Response (with citations)
```

**Services needed:**
- Azure OpenAI (chat + embeddings)
- Azure AI Search (document indexing + retrieval)
- Azure Functions or Container Apps (API)
- Azure Blob Storage (source documents)
- Azure Monitor / Application Insights (logging)

### Pattern 2: Agent with Tools

```
User → Azure OpenAI (with function calling)
         ↓
    Tool: Azure AI Search (knowledge lookup)
    Tool: Azure SQL Database (data queries)
    Tool: Azure Functions (custom actions)
         ↓
    Response (grounded in tool results)
```

### Pattern 3: Document Processing Pipeline

```
Documents arrive (Blob Storage trigger)
         ↓
    Azure Function 1: Extract text (OCR if PDF)
         ↓
    Azure Function 2: Chunk documents
         ↓
    Azure Function 3: Generate embeddings (Azure OpenAI)
         ↓
    Azure Function 4: Index to AI Search
         ↓
    Ready for retrieval
```

---

## Cost Reference (Azure OpenAI, Pay-As-You-Go)

| Model | Input (per 1K tokens) | Output (per 1K tokens) |
|-------|----------------------|----------------------|
| gpt-4o-mini | $0.000150 | $0.000600 |
| gpt-4o | $0.002500 | $0.010000 |
| gpt-4o (128k context) | $0.002500 | $0.010000 |
| text-embedding-3-small | $0.000020 | N/A |
| text-embedding-3-large | $0.000130 | N/A |

### Azure AI Search Pricing
- Standard S1 tier: ~$250/month (15M documents, 25 QPS)
- Standard S2 tier: ~$1000/month (10x capacity)
- Free tier available (3 indexes, 50MB storage, 50 QPS) — good for dev

---

## Key Azure-Specific Tips

1. **Use managed identity in production** — No API keys needed, auto-rotates
2. **Use Application Insights** — Track every LLM call with custom telemetry
3. **Use Azure API Management** — For rate limiting, caching, and API versioning
4. **Use Azure Container Apps** — Auto-scales to zero, cheaper than App Service for AI
5. **Use Azure Front Door** — For global AI API with caching and WAF
