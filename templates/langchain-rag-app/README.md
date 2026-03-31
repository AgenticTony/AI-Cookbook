# LangChain RAG App Template

A production-ready RAG (Retrieval-Augmented Generation) application using LangChain, Claude, and ChromaDB.

## Features

- PDF and text document upload
- Automatic chunking and embedding
- Similarity-based retrieval
- Streaming responses from Claude
- Clean Streamlit UI

## Quick Start

```bash
# 1. Copy this template
cp -r templates/langchain-rag-app/ my-rag-app/

# 2. Create virtual environment
cd my-rag-app
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your Anthropic API key

# 5. Run the app
streamlit run app.py

# 6. Open http://localhost:8501
```

## Project Structure

```
langchain-rag-app/
├── app.py                      # Streamlit application
├── config.py                   # Settings and configuration
├── ingestion/
│   ├── loader.py              # Document loaders (PDF, TXT)
│   ├── chunker.py             # Text splitter
│   └── embedder.py            # Embedding with ChromaDB
├── retrieval/
│   └── retriever.py           # Similarity search retriever
├── generation/
│   └── chain.py               # RAG chain with langchain-anthropic
├── requirements.txt
├── .env.example
└── README.md
```

## Environment Variables

```env
ANTHROPIC_API_KEY=your_api_key_here
```

## Tech Stack

- **Streamlit** - Web UI
- **LangChain** - Orchestration framework
- **langchain-anthropic** - Claude integration (`ChatAnthropic`)
- **ChromaDB** - Vector database
- **langchain-voyageai** - Embeddings
- **PyPDF** - PDF parsing

## Model Used

Claude Sonnet 4.6 (`claude-sonnet-4-20250514`)

## How It Works

1. **Ingestion**: Documents are loaded, split into chunks, and embedded
2. **Retrieval**: User questions are embedded and matched against document chunks
3. **Generation**: Claude generates answers using retrieved context
