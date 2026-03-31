"""Health check endpoint."""

from fastapi import APIRouter

from app.models import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Simple health check endpoint."""
    return HealthResponse(
        status="healthy",
        service="Python AI Service",
        version="0.1.0",
    )
