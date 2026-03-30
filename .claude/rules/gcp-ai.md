---
paths:
  - "**/*.py"
  - "**/requirements*.txt"
  - "**/*.yaml"
---

# Google Cloud AI Engineering Rules

When building AI applications on Google Cloud:

## Vertex AI
- Use `google-cloud-aiplatform` SDK for model inference
- Use `vertexai.init(project=PROJECT_ID, location=LOCATION)` at module level
- Use `generative_models.GenerativeModel` for Gemini models
- Use `GenerationConfig` to set temperature, max_output_tokens, top_p
- Use `safety_settings` to configure content filtering thresholds
- Use streaming with `model.generate_content_stream()` for long responses
- Use multimodal input (text + images) with `Part.from_image()` and `Part.from_text()`

## Google Cloud Functions + AI
- Use Cloud Functions (2nd gen) for AI request handling
- Use Python 3.11+ runtime
- Set timeout up to 60 minutes for long inference
- Use Cloud Tasks for async AI processing (enqueuing, retrying)
- Use Eventarc for event-driven triggers

## Vertex AI Search (formerly Discovery Engine)
- Use for production RAG with built-in search + ranking
- Supports hybrid search (semantic + keyword)
- Use the `DataStore` for document ingestion, `SearchEngine` for queries
- Supports website crawling, BigQuery, Cloud Storage as data sources

## GCS & BigQuery for RAG
- Use Cloud Storage for document storage (PDF, DOCX, text files)
- Use Cloud Functions triggered by GCS uploads for auto-ingestion
- Use BigQuery for structured data queries alongside AI responses
- Use `cloud-storage-transfer` for bulk document ingestion

## GCP Secrets & Security
- Use Secret Manager for API keys and credentials
- Use Application Default Credentials (ADC) for auth (no explicit key management)
- Use IAM service accounts with least-privilege permissions
- Use VPC Service Controls for data exfiltration protection

## Cost Management
- Use `gemini-1.5-flash` for cost-sensitive workloads
- Use `gemini-1.5-pro` only when quality demands it
- Monitor with Cloud Billing reports (filter by service: "AI Platform")
- Set budget alerts in Google Cloud Console

## Deployment
- Use Cloud Run for containerized AI services (auto-scaling, pay-per-request)
- Use Cloud Run Jobs for batch AI processing
- Use Artifact Registry for Docker images
- Use Cloud Logging for structured logs, Cloud Monitoring for metrics
