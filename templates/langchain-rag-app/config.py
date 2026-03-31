"""Application configuration settings."""

import os
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Settings:
    """Application settings with environment variable fallbacks."""

    # Anthropic
    anthropic_api_key: str = os.getenv(
        "ANTHROPIC_API_KEY", ""
    )

    # Model
    model: str = "claude-sonnet-4-20250514"
    temperature: float = 0.7
    max_tokens: int = 4096

    # Embeddings ( Voyage AI for Claude-compatible embeddings)
    embedding_model: str = "voyage-law-2"  # Good for general text
    # Alternative: use Cohere or OpenAI embeddings

    # Chunking
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # Retrieval
    top_k: int = 4

    # ChromaDB
    chroma_persist_directory: str = "./chroma_db"
    chroma_collection_name: str = "documents"


# Singleton instance
settings = Settings()
