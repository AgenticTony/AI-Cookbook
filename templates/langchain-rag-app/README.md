# LangChain RAG App Template

> LangChain + ChromaDB + Streamlit — Interactive document Q&A application.

## Stack

- **AI Framework:** LangChain
- **LLM:** OpenAI GPT-4o-mini (configurable)
- **Vector Store:** ChromaDB (local, persistent)
- **UI:** Streamlit
- **Deployment:** Docker

## Quick Start

```bash
# 1. Copy this template
cp -r templates/langchain-rag-app/ my-rag-app/

# 2. Create virtual environment
cd my-rag-app
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your OpenAI API key

# 5. Run the app
streamlit run app.py
```

## Project Structure

```
langchain-rag-app/
├── app.py                      # Streamlit application (main entry point)
├── config.py                   # Configuration (models, chunking, etc.)
├── ingestion/
│   ├── __init__.py
│   ├── loader.py               # Document loaders (PDF, DOCX, TXT, HTML)
│   ├── chunker.py              # Chunking strategies
│   └── embedder.py             # Embedding and indexing
├── retrieval/
│   ├── __init__.py
│   ├── retriever.py            # Retrieval with hybrid search
│   └── reranker.py             # Optional re-ranking
├── generation/
│   ├── __init__.py
│   └── chain.py                # RAG chain (retrieval + generation)
├── evaluation/
│   ├── __init__.py
│   └── eval.py                 # RAG evaluation framework
├── data/                       # Uploaded documents (gitignored)
│   └── chroma_db/              # ChromaDB persistent storage
├── tests/
│   ├── test_chunker.py
│   ├── test_retriever.py
│   └── test_eval.py
├── requirements.txt
├── Dockerfile
├── .env.example
└── README.md
```

## Key Implementation

### Document Ingestion Pipeline

```python
# ingestion/loader.py
from langchain.document_loaders import PyPDFLoader, TextLoader, UnstructuredHTMLLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from ingestion.embedder import embed_and_index
import os

def load_documents(directory: str) -> list:
    """Load documents from a directory."""
    documents = []
    
    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        
        if filename.endswith(".pdf"):
            loader = PyPDFLoader(filepath)
        elif filename.endswith(".txt") or filename.endswith(".md"):
            loader = TextLoader(filepath)
        elif filename.endswith(".html"):
            loader = UnstructuredHTMLLoader(filepath)
        else:
            continue
        
        docs = loader.load()
        
        # Add source metadata to each document
        for doc in docs:
            doc.metadata["source"] = filename
        
        documents.extend(docs)
    
    return documents

# ingestion/chunker.py
def chunk_documents(
    documents: list,
    chunk_size: int = 500,
    chunk_overlap: int = 100,
) -> list:
    """Split documents into chunks using recursive character splitting."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )
    
    chunks = splitter.split_documents(documents)
    
    # Add chunk metadata
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = f"{chunk.metadata['source']}_{i}"
    
    return chunks
```

### RAG Chain

```python
# generation/chain.py
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from retrieval.retriever import get_retriever

def create_rag_chain():
    """Create a RAG chain with retrieval + generation."""
    
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.0)
    retriever = get_retriever()
    
    template = """Answer the question based ONLY on the provided context.

If the context doesn't contain enough information, say "I don't have enough information to answer that."

Context:
{context}

Question: {question}

Answer:"""
    
    prompt = ChatPromptTemplate.from_template(template)
    
    def format_docs(docs):
        return "\n\n---\n\n".join(
            f"[Source: {doc.metadata.get('source', 'unknown')}]\n{doc.page_content}"
            for doc in docs
        )
    
    chain = (
        {
            "context": retriever | format_docs,
            "question": lambda x: x["question"],
        }
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return chain
```

### Streamlit App

```python
# app.py
import streamlit as st
from generation.chain import create_rag_chain
from ingestion.ingester import ingest_directory

st.set_page_config(page_title="RAG Q&A", page_icon="📚")

st.title("📚 Document Q&A")
st.caption("Upload documents and ask questions about them")

# Sidebar: Document management
with st.sidebar:
    st.header("Documents")
    uploaded_files = st.file_uploader(
        "Upload documents",
        type=["pdf", "txt", "md", "html"],
        accept_multiple_files=True,
    )
    
    if uploaded_files and st.button("Process Documents"):
        with st.spinner("Processing documents..."):
            for file in uploaded_files:
                # Save and process
                filepath = f"data/uploads/{file.name}"
                with open(filepath, "wb") as f:
                    f.write(file.getbuffer())
            
            # Ingest
            from ingestion import ingest_directory
            count = ingest_directory("data/uploads")
            st.success(f"Indexed {count} document chunks!")
            st.rerun()

# Main: Chat interface
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a question about your documents..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        with st.spinner("Searching documents..."):
            chain = create_rag_chain()
            response = chain.invoke({"question": prompt})
            st.markdown(response)
    
    st.session_state.messages.append({"role": "assistant", "content": response})
```

## Environment Variables

```env
# .env
OPENAI_API_KEY=sk-...
DEFAULT_MODEL=gpt-4o-mini
CHUNK_SIZE=500
CHUNK_OVERLAP=100
EMBEDDING_MODEL=text-embedding-3-small
```

## Requirements

```
streamlit>=1.30.0
langchain>=0.1.0
langchain-openai>=0.0.5
langchain-community>=0.0.10
chromadb>=0.4.0
pypdf>=3.0.0
unstructured>=0.10.0
python-dotenv>=1.0.0
tiktoken>=0.5.0
```

## Docker Deployment

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

```bash
docker build -t rag-app .
docker run -p 8501:8501 -e OPENAI_API_KEY=sk-... -v ./data:/app/data rag-app
```
