"""Document loading utilities."""

from io import BytesIO
from typing import List

from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader


def load_documents(uploaded_files) -> List[Document]:
    """Load documents from uploaded files.

    Args:
        uploaded_files: List of Streamlit UploadedFile objects

    Returns:
        List of Document objects

    Raises:
        ValueError: If no files provided or unsupported file type
    """
    if not uploaded_files:
        raise ValueError("No files provided")

    documents = []

    for uploaded_file in uploaded_files:
        filename = uploaded_file.name.lower()

        # Save to temporary file for loaders that need file paths
        with BytesIO(uploaded_file.getvalue()) as buffer:
            temp_path = f"/tmp/{uploaded_file.name}"
            with open(temp_path, "wb") as f:
                f.write(buffer.read())

            try:
                if filename.endswith(".pdf"):
                    loader = PyPDFLoader(temp_path)
                    docs = loader.load()
                elif filename.endswith(".txt"):
                    loader = TextLoader(temp_path, encoding="utf-8")
                    docs = loader.load()
                else:
                    raise ValueError(f"Unsupported file type: {filename}")

                # Add source metadata
                for doc in docs:
                    doc.metadata["source"] = uploaded_file.name

                documents.extend(docs)

            except Exception as e:
                raise RuntimeError(f"Error loading {uploaded_file.name}: {e}") from e

    return documents
