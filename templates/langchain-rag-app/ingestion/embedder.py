"""Embedding and vector storage utilities."""

from typing import List

import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma
from langchain_voyageai import VoyageAIEmbeddings

from config import settings


def embed_documents(documents: List[Document]) -> "VectorRetriever":
    """Embed documents and store in ChromaDB.

    Args:
        documents: List of Document objects to embed

    Returns:
        VectorRetriever for the embedded documents

    Raises:
        ValueError: If embedding model requires API key
        RuntimeError: If embedding fails
    """
    # Initialize embeddings
    try:
        embeddings = VoyageAIEmbeddings(
            voyage_api_key=settings.anthropic_api_key,  # Voyage key often same setup
            model=settings.embedding_model,
        )
    except Exception as e:
        raise RuntimeError(f"Failed to initialize embeddings: {e}") from e

    # Create or get ChromaDB collection
    try:
        vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=embeddings,
            persist_directory=settings.chroma_persist_directory,
            collection_name=settings.chroma_collection_name,
        )

        # Return retriever
        return vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": settings.top_k},
        )
    except Exception as e:
        raise RuntimeError(f"Failed to create vector store: {e}") from e
