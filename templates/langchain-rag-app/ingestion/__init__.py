"""Document ingestion module."""

__all__ = ["load_documents", "chunk_documents", "embed_documents"]

from ingestion.loader import load_documents
from ingestion.chunker import chunk_documents
from ingestion.embedder import embed_documents
