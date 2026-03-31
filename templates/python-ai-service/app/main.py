"""FastAPI application entry point."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.middleware import RateLimitMiddleware, register_error_handlers
from app.routes.chat import router as chat_router
from app.routes.health import router as health_router

settings = get_settings()

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs" if settings.environment != "production" else None,
    redoc_url="/redoc" if settings.environment != "production" else None,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.environment == "development" else [],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Custom middleware
app.add_middleware(RateLimitMiddleware)

# Register routes
app.include_router(health_router)
app.include_router(chat_router)

# Register error handlers
register_error_handlers(app)


@app.on_event("startup")
async def startup() -> None:
    """Run on application startup."""
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Environment: {settings.environment}")


@app.on_event("shutdown")
async def shutdown() -> None:
    """Run on application shutdown."""
    logger.info("Shutting down")
