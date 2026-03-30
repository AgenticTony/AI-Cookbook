# Python AI Service Template

> FastAPI + OpenAI + PostgreSQL — A production-ready AI service starter kit.

## Stack

- **API:** FastAPI with async support
- **LLM:** OpenAI GPT-4o-mini (with fallback to Haiku)
- **Database:** PostgreSQL + SQLAlchemy
- **Cache:** Redis (optional)
- **Deployment:** Docker + Docker Compose

## Quick Start

```bash
# 1. Copy this template
cp -r templates/python-ai-service/ my-ai-project/

# 2. Install dependencies
cd my-ai-project
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 4. Run with Docker Compose
docker-compose up -d

# 5. Test the API
curl http://localhost:8000/health
```

## Project Structure

```
python-ai-service/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Environment configuration
│   ├── models.py            # Pydantic models for API
│   ├── database.py          # Database connection & ORM models
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── client.py        # LLM API client with retry & fallback
│   │   ├── prompts.py       # Prompt templates
│   │   └── cost.py          # Token counting & cost tracking
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── chat.py          # Chat endpoint
│   │   └── health.py        # Health check
│   └── middleware/
│       ├── __init__.py
│       ├── rate_limit.py    # Rate limiting
│       └── error_handler.py # Global error handling
├── tests/
│   ├── test_chat.py
│   └── test_prompts.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Environment Variables

```env
# LLM Configuration
OPENAI_API_KEY=sk-...
DEFAULT_MODEL=gpt-4o-mini
FALLBACK_MODEL=gpt-4o-mini
MAX_TOKENS=1000
TEMPERATURE=0.0

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/ai_service

# Redis (optional)
REDIS_URL=redis://localhost:6379

# Security
API_KEY=your-api-key-here
RATE_LIMIT_PER_MINUTE=60
MAX_COST_PER_REQUEST_USD=0.10
```
