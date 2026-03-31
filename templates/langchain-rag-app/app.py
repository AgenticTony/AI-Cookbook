"""Streamlit RAG application with Claude and ChromaDB."""

import streamlit as st
from config import settings
from ingestion.loader import load_documents
from ingestion.chunker import chunk_documents
from ingestion.embedder import embed_documents
from retrieval.retriever import VectorRetriever
from generation.chain import create_rag_chain


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if "retriever" not in st.session_state:
        st.session_state.retriever = None
    if "processed_files" not in st.session_state:
        st.session_state.processed_files = []
    if "messages" not in st.session_state:
        st.session_state.messages = []


def render_chat_message(role: str, content: str):
    """Render a chat message bubble."""
    with st.chat_message(role):
        st.markdown(content)


def main():
    """Main application entry point."""
    st.set_page_config(
        page_title="RAG Chat with Claude",
        page_icon="🤖",
        layout="centered",
    )

    st.title("📚 RAG Chat with Claude")
    st.caption("Upload documents and chat with them using Claude Sonnet 4.6")

    initialize_session_state()

    # Sidebar for document upload
    with st.sidebar:
        st.header("Document Management")

        uploaded_files = st.file_uploader(
            "Upload PDF or text files",
            type=["pdf", "txt"],
            accept_multiple_files=True,
        )

        if st.button("Process Documents", type="primary"):
            if uploaded_files:
                with st.spinner("Processing documents..."):
                    try:
                        # Load documents
                        docs = load_documents(uploaded_files)

                        # Chunk documents
                        chunks = chunk_documents(docs)

                        # Embed and store
                        st.session_state.retriever = embed_documents(chunks)

                        st.session_state.processed_files = [
                            f.name for f in uploaded_files
                        ]

                        st.success(
                            f"Processed {len(docs)} documents into "
                            f"{len(chunks)} chunks."
                        )
                    except Exception as e:
                        st.error(f"Error processing documents: {e}")
            else:
                st.warning("Please upload at least one file.")

        st.divider()

        if st.session_state.processed_files:
            st.subheader("Processed Documents")
            for filename in st.session_state.processed_files:
                st.text(filename)

        st.divider()
        st.caption(f"Model: claude-sonnet-4-20250514")

    # Main chat interface
    if not st.session_state.retriever:
        st.info("👆 Upload and process some documents to start chatting!")
        return

    # Display chat history
    for message in st.session_state.messages:
        render_chat_message(message["role"], message["content"])

    # Chat input
    if prompt := st.chat_input("Ask a question about your documents"):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        render_chat_message("user", prompt)

        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    chain = create_rag_chain(st.session_state.retriever)
                    response = chain.invoke({"question": prompt})

                    st.markdown(response)

                    # Add to history
                    st.session_state.messages.append(
                        {"role": "assistant", "content": response}
                    )
                except Exception as e:
                    st.error(f"Error generating response: {e}")


if __name__ == "__main__":
    main()
