# AWS Bedrock Deep Dive

> **Version:** 1.0
> **Scope:** Amazon Bedrock, model routing, guardrails, Lambda integration, cost optimization

---

## Amazon Bedrock Overview

Bedrock provides access to foundation models through a unified API:

| Provider | Models Available |
|----------|-----------------|
| **Anthropic** | Claude 3.5 Sonnet, Claude 3 Haiku, Claude Instant |
| **Meta** | Llama 3.1 (8B, 70B, 405B) |
| **Mistral** | Mistral 7B, Mixtral 8x7B, Mistral Large |
| **Amazon** | Titan Text, Titan Embeddings, Titan Multimodal |
| **Cohere** | Command, Command R, Embed |
| **AI21** | Jurassic-2 |

### SDK Setup

```python
import boto3
import json

# Create Bedrock Runtime client
bedrock = boto3.client(
    service_name="bedrock-runtime",
    region_name="eu-north-1",  # or us-east-1, eu-west-1
)

# Anthropic Claude via Bedrock
def invoke_claude(prompt: str, model_id: str = "anthropic.claude-3-5-sonnet-20241022-v2:0"):
    response = bedrock.invoke_model(
        modelId=model_id,
        contentType="application/json",
        accept="application/json",
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt}],
        }),
    )
    result = json.loads(response["body"].read())
    return result["content"][0]["text"]
```

### Streaming

```python
def invoke_claude_stream(prompt: str):
    response = bedrock.invoke_model_with_response_stream(
        modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
        contentType="application/json",
        accept="application/json",
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt}],
            "stream": True,
        }),
    )
    
    for event in response["body"]:
        chunk = json.loads(event["chunk"]["bytes"])
        if chunk["type"] == "content_block_delta":
            yield chunk["delta"]["text"]
```

### Cross-Model Inference (Different providers have different request formats)

```python
# Each provider has a slightly different request format
MODELS = {
    "anthropic": {
        "claude-3-5-sonnet": "anthropic.claude-3-5-sonnet-20241022-v2:0",
        "claude-3-haiku": "anthropic.claude-3-haiku-20240307-v1:0",
    },
    "meta": {
        "llama-3.1-70b": "meta.llama3-1-70b-instruct-v1:0",
        "llama-3.1-8b": "meta.llama3-1-8b-instruct-v1:0",
    },
    "mistral": {
        "mistral-large": "mistral.mistral-large-2407-v1:0",
        "mixtral-8x7b": "mistral.mixtral-8x7b-instruct-v1:0",
    },
    "amazon": {
        "titan-text": "amazon.titan-text-premier-v1:0",
    },
}
```

---

## Bedrock Guardrails

Configure content filtering at the model level:

```python
# Apply guardrails when invoking
response = bedrock.apply_guardrail(
    guardrailIdentifier="guardrail-id",
    guardrailVersion="DRAFT",
    source="OUTPUT",
    content=[{"text": {"text": llm_output}}],
)

# Check if guardrails blocked the output
guardrail_result = json.loads(response["response"]["body"].read())
if guardrail_result["action"] == "GUARDRAIL_INTERVENED":
    # Content was blocked — use fallback
    return safe_fallback_response()
```

**Guardrail features:**
- Content filters (hate, violence, sexual, misconduct)
- Denied topics (custom blocked topics)
- Word filters (block specific words/phrases)
- Sensitive information filters (PII detection and masking)
- Contextual grounding check (verify response is grounded in source)

---

## Bedrock Agents

```python
from boto3 import client

agent_client = client("bedrock-agent-runtime")

# Invoke an agent
response = agent_client.invoke_agent(
    agentId="agent-id",
    agentAliasId="agent-alias-id",
    sessionId="unique-session-id",
    inputText="What is the refund policy?",
)

for event in response.get("completion", []):
    if "chunk" in event:
        print(event["chunk"]["bytes"].decode("utf-8"), end="")
```

---

## Bedrock + Lambda Pattern

Common pattern: API Gateway → Lambda → Bedrock

```python
# Lambda handler for AI API
import json
import boto3

bedrock = boto3.client("bedrock-runtime")

def lambda_handler(event, context):
    body = json.loads(event["body"])
    prompt = body.get("prompt", "")
    
    # Guard: validate input
    if not prompt or len(prompt) > 4000:
        return {"statusCode": 400, "body": json.dumps({"error": "Invalid prompt"})}
    
    # Invoke Bedrock
    response = bedrock.invoke_model(
        modelId="anthropic.claude-3-haiku-20240307-v1:0",  # Use Haiku for cost
        contentType="application/json",
        accept="application/json",
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 500,
            "messages": [{"role": "user", "content": prompt}],
        }),
    )
    
    result = json.loads(response["body"].read())
    output = result["content"][0]["text"]
    
    return {
        "statusCode": 200,
        "body": json.dumps({
            "response": output,
            "model": "claude-3-haiku",
            "tokens": result.get("usage", {}),
        }),
    }
```

---

## Bedrock + OpenSearch (RAG)

```python
from opensearchpy import OpenSearch, RequestsHttpConnection
from requests_aws4auth import AWS4Auth
import boto3

# Connect to OpenSearch with AWS auth
session = boto3.Session()
credentials = session.get_credentials()
awsauth = AWS4Auth(
    credentials.access_key,
    credentials.secret_key,
    region,
    "es",
    session_token=credentials.token,
)

os_client = OpenSearch(
    hosts=[{"host": opensearch_domain, "port": 443}],
    http_auth=awsauth,
    use_ssl=True,
    verify_certs=True,
    connection_class=RequestsHttpConnection,
)

def hybrid_search(query: str, query_embedding: list[float], top_k: int = 5):
    """Hybrid search combining BM25 + k-NN vector search."""
    body = {
        "size": top_k,
        "query": {
            "hybrid": {
                "queries": [
                    {
                        "multi_match": {
                            "query": query,
                            "fields": ["content"],
                            "type": "best_fields",
                        }
                    },
                    {
                        "knn": {
                            "embedding": {
                                "vector": query_embedding,
                                "k": 50,
                            }
                        }
                    },
                ],
            }
        },
    }
    
    response = os_client.search(index="documents", body=body)
    return response["hits"]["hits"]
```

---

## Cost Reference (Bedrock, On-Demand)

| Model | Input (per 1K tokens) | Output (per 1K tokens) |
|-------|----------------------|----------------------|
| Claude 3.5 Sonnet | $0.003 | $0.015 |
| Claude 3 Haiku | $0.00025 | $0.00125 |
| Llama 3.1 70B | $0.00260 | $0.00360 |
| Llama 3.1 8B | $0.00030 | $0.00060 |
| Mistral Large | $0.004 | $0.012 |
| Mixtral 8x7B | $0.00045 | $0.00070 |
| Titan Text Premier | $0.001 | $0.002 |

### Cost Optimization Tips
1. **Use Claude Haiku or Llama 3.1 8B** for classification, extraction, routing
2. **Use Provisioned Throughput** for production (guaranteed capacity, 24h commitment)
3. **Use Intelligent Tiering** for prompt caching (new Bedrock feature)
4. **Track with Cost Explorer** — filter by service "Amazon Bedrock"
5. **Use Budgets** — set alerts at $X monthly
