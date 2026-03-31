"""RAG chain creation utilities."""

from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from config import settings
from retrieval.retriever import VectorRetriever


# RAG prompt template
RAG_TEMPLATE = """
You are Claude, a helpful AI assistant made by Anthropic. Use the following context
from documents to answer the user's question accurately.

Context:
{context}

Question: {question}

Instructions:
- Base your answer ONLY on the provided context
- If the context doesn't contain the answer, say "I don't have enough information to answer that"
- Be concise but thorough
- Cite relevant parts of the context when helpful

Answer:
"""


def create_rag_chain(retriever: VectorRetriever):
    """Create a RAG chain for document QA.

    Args:
        retriever: Vector retriever for document lookup

    Returns:
        Runnable chain that takes a question and returns an answer

    Raises:
        RuntimeError: If chain creation fails
    """
    try:
        # Initialize LLM
        llm = ChatAnthropic(
            model=settings.model,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
            api_key=settings.anthropic_api_key,
        )

        # Create prompt
        prompt = ChatPromptTemplate.from_template(RAG_TEMPLATE)

        # Format documents for context
        def format_docs(docs):
            return "\n\n".join(
                f"[{i}] {doc.page_content}"
                for i, doc in enumerate(docs, 1)
            )

        # Build RAG chain
        chain = (
            {
                "context": retriever | format_docs,
                "question": RunnablePassthrough(),
            }
            | prompt
            | llm
            | StrOutputParser()
        )

        return chain

    except Exception as e:
        raise RuntimeError(f"Failed to create RAG chain: {e}") from e
