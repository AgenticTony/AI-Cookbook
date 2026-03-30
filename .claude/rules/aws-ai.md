---
paths:
  - "**/*.py"
  - "**/requirements*.txt"
  - "**/template.yaml"
  - "**/sam*.yaml"
---

# AWS AI Engineering Rules

When building AI applications on AWS:

## Amazon Bedrock
- Use `boto3` with the `bedrock-runtime` client for model inference
- Use `bedrock-agent-runtime` for agent-based workflows
- Use `InvokeModelWithResponseStream` for streaming responses
- Always specify `modelId` explicitly — Bedrock model IDs change
- Use `AnthropicClaude` models via Bedrock (access Anthropic through AWS billing)
- Configure guardrails through the Bedrock console (content filters, denied topics, word filters)
- Use provisioned throughput for production workloads (on-demand has rate limits)

## AWS Lambda + AI
- Use Lambda for event-driven AI processing (SQS triggers, API Gateway)
- Keep Lambda packages small: only include `boto3` stubs (it's pre-installed)
- Use Lambda Layers for shared AI dependencies
- Set timeout to 15 minutes (max) for long inference calls
- Use `Powertools for AWS Lambda` for structured logging and tracing

## Amazon OpenSearch Service
- Use OpenSearch for vector search (supports k-NN with approximate search)
- Use `opensearch-py` SDK with the `vector_search` functionality
- Enable `ultra_warm` or `cold` storage tiers for cost optimization
- Use hybrid search: combine `match` (BM25) + `knn` (vector) queries

## AWS Secrets & Security
- Use AWS Secrets Manager for API keys and credentials
- Use IAM roles (not access keys) for Lambda-to-Bedrock authorization
- Use `boto3` session with `sts:AssumeRole` for cross-account access
- Never hardcode AWS credentials — use `boto3` default credential chain

## Cost Management
- Use AWS Cost Explorer to monitor Bedrock usage by model and region
- Use On-Demand for dev, Provisioned for production
- Set AWS Budgets alerts for Bedrock spending
- Use Spot/Reserved instances for supporting EC2 infrastructure

## Deployment
- Use AWS SAM or CDK for infrastructure as code
- Use API Gateway (REST or HTTP) for AI service endpoints
- Use CloudWatch for metrics, X-Ray for distributed tracing
- Use S3 for document storage (RAG pipelines, uploaded files)

See @docs/AWS-BEDROCK.md for deep-dive patterns and architecture examples.
