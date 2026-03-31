"""Chat completion endpoint."""

import logging

from fastapi import APIRouter, HTTPException, Request, status

from app.llm.client import AnthropicClient
from app.models import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v1", tags=["Chat"])
_client: AnthropicClient | None = None


def get_client() -> AnthropicClient:
    """Get or create the Anthropic client singleton."""
    global _client
    if _client is None:
        _client = AnthropicClient()
    return _client


@router.post("/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def chat_completion(request: ChatRequest, http_request: Request) -> ChatResponse:
    """Process chat completion request using Claude.

    Args:
        request: Chat request with messages and optional parameters
        http_request: FastAPI request object for client context

    Returns:
        ChatResponse with generated content and usage info

    Raises:
        HTTPException: For client errors (4xx) or server errors (5xx)
    """
    try:
        client = get_client()
        response = await client.chat(request)
        return response

    except ValueError as e:
        # Validation/cost limit errors
        logger.warning(f"Validation error: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    except PermissionError as e:
        # Auth/key errors from Anthropic
        logger.error(f"Authentication error: {e}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")

    except ConnectionError as e:
        # Network/connection errors
        logger.error(f"Connection error: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Service unavailable"
        )

    except Exception as e:
        # Unexpected errors
        logger.exception(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal server error"
        )
