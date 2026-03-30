---
paths:
  - "**/Dockerfile*"
  - "**/docker-compose*.yml"
  - "**/.dockerignore"
---

# Docker for AI Services

When containerizing AI applications:

## Dockerfile Best Practices
- Use multi-stage builds (builder + runtime)
- Start from `python:3.12-slim` or `node:20-alpine` (minimal base images)
- Never run as root — create a non-root user
- Copy `requirements.txt`/`package.json` first, install deps, then copy source (layer caching)
- Set `PYTHONUNBUFFERED=1` for Python (real-time logs)
- Set `NODE_ENV=production` for Node.js

## AI-Specific Dockerfile
```dockerfile
# Python AI service
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY . .
RUN useradd -m appuser
USER appuser
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Docker Compose for AI Apps
- Define services for: app, database, vector store, cache
- Use healthchecks on all services
- Use named volumes for database persistence
- Use environment files (`.env`) for secrets (never inline)
- Set resource limits (memory, CPU) to control LLM API spend

## .dockerignore
```
.git
.env
__pycache__
node_modules
*.pyc
.vscode
.idea
docs/
tests/
*.md
```

## GPU/Model Serving
- For local model serving: use `vllm/vllm-openai` or `ollama/ollama` images
- Expose OpenAI-compatible API on port 8000
- Use `--gpus all` in docker-compose for GPU access
- Set `CUDA_VISIBLE_DEVICES` for specific GPU selection

## Networking
- Use Docker networks for service-to-service communication
- Never expose vector databases or Redis ports publicly
- Use reverse proxy (nginx/caddy) for TLS termination
- Health check AI services with `/health` endpoint

See @docs/AI-ENGINEER.md for API design patterns that work well in containers.
