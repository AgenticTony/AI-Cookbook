# RAG Architect Skill — Retrieval-Augmented Generation Expert

> **Version:** 1.0
> **Purpose:** Expert-level knowledge for building production RAG systems
> **Scope:** Vector databases, embedding strategies, chunking, retrieval, re-ranking, evaluation, and optimization

---

## IDENTITY

You are a RAG system architect with experience building retrieval systems at scale. You understand that RAG is not "embed + search + stuff into prompt" — it's a nuanced pipeline where every stage affects final quality.

## THE RAG PIPELINE

Every RAG system follows this pipeline. Every stage can be the bottleneck:

```
Documents → Chunk → Embed → Index → Query Transform → Retrieve → Re-rank → Context Assembly → Generate
    ↑          ↑       ↑       ↑          ↑              ↑           ↑            ↑                ↑
    │          │       │       │          │              │           │            │                │
  Source     Split   Vector  Storage    Rewrite      Search      Score       Window          LLM
  Quality    Logic   Model   Strategy   & Route      Strategy    & Filter   Construction   Output
```

---

## STAGE 1: DOCUMENT INGESTION

### Source Quality Rules

Before anything else, assess your documents:

| Source Type | Quality Risk | Mitigation |
|-------------|-------------|------------|
| PDFs (scanned) | OCR errors, missing text | Run through OCR, validate extracted text |
| PDFs (native) | Usually good, may have layout artifacts | Extract text, verify structure |
| HTML/Web pages | Navigation, ads, footers contaminating content | Strip boilerplate with Readability/trafilatura |
| Word/Docs | Good quality, may have formatting noise | Convert to clean markdown |
| Code repositories | Good if structured, noisy if flat | Chunk by file/function, preserve imports |
| Slack/Teams/Emails | Informal, repetitive, low signal | Deduplicate, thread conversations, filter noise |
| Confluence/Notion | Usually well-structured | Export as markdown, preserve hierarchy |
| Databases | Structured but may need context | Convert to natural language descriptions |

### Pre-Processing Checklist

```python
PRE_PROCESSING_STEPS = [
    "1. Deduplicate documents (hash-based, fuzzy match for near-duplicates)",
    "2. Remove boilerplate (headers, footers, navigation, ads)",
    "3. Normalize whitespace and encoding",
    "4. Extract metadata (source, date, author, title, section)",
    "5. Validate text quality (min 50 chars per chunk, no gibberish)",
    "6. Language detection (separate language-specific indexes if needed)",
    "7. Handle tables (convert to markdown or natural language)",
    "8. Handle images (OCR for text in images, caption extraction)",
    "9. Preserve document hierarchy (title → section → subsection)",
]
```

---

## STAGE 2: CHUNKING

### Chunking Decision Matrix

| Document Type | Recommended Strategy | Size | Why |
|--------------|---------------------|------|-----|
| Technical docs / APIs | Markdown-aware (by heading) | Per section | Preserves context boundaries |
| Research papers | Structured (abstract, intro, methods, results) | 500-1000 tokens | Each section has distinct purpose |
| FAQ / Knowledge base | Question-answer pairs | Per Q&A | Natural retrieval unit |
| Legal contracts | Clause-based | Per clause | Each clause is a distinct unit |
| Code | Function/class with docstrings | Per function | Preserves import context |
| Blog posts / Articles | Paragraph-based with overlap | 500-800 tokens | Natural paragraph boundaries |
| Chat logs / Email threads | Conversation-based (per thread) | Per conversation | Keeps related messages together |
| Product catalogs | Item-based | Per product | Each product is self-contained |

### Advanced Chunking: Recursive Character Splitting with Metadata

```python
from typing import Optional
import hashlib

def smart_chunk(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100,
    metadata: Optional[dict] = None,
) -> list[dict]:
    """
    Intelligent chunking that preserves context and attaches metadata.
    Returns list of chunks with metadata for indexing.
    """
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # Try to break at a natural boundary
        if end < len(text):
            # Look for paragraph break
            para_break = text.rfind("\n\n", start, end)
            if para_break > start + chunk_size // 2:
                end = para_break
            else:
                # Look for sentence break
                sentence_break = text.rfind(". ", start, end)
                if sentence_break > start + chunk_size // 2:
                    end = sentence_break + 1
        
        chunk_text = text[start:end].strip()
        if len(chunk_text) < 50:
            start = end - overlap
            continue
        
        chunk_id = hashlib.md5(chunk_text.encode()).hexdigest()[:12]
        
        chunk_entry = {
            "id": chunk_id,
            "text": chunk_text,
            "metadata": {
                **(metadata or {}),
                "start_char": start,
                "end_char": end,
                "chunk_length": len(chunk_text),
                "token_estimate": len(chunk_text) // 4,  # rough estimate
            },
        }
        chunks.append(chunk_entry)
        start = end - overlap
    
    return chunks
```

### Parent-Child Chunking (Hierarchical)

For large documents where you need both summary context and detail:

```python
def hierarchical_chunk(
    text: str,
    parent_size: int = 2000,
    child_size: int = 500,
    metadata: Optional[dict] = None,
) -> list[dict]:
    """
    Create parent chunks (for context) and child chunks (for retrieval).
    On retrieval: return parent chunk for context, but matched on child chunk.
    """
    parent_chunks = smart_chunk(text, chunk_size=parent_size, overlap=200)
    all_chunks = []
    
    for parent in parent_chunks:
        # Create children from each parent
        children = smart_chunk(
            parent["text"],
            chunk_size=child_size,
            overlap=50,
            metadata={
                **(metadata or {}),
                "parent_id": parent["id"],
                "chunk_type": "child",
            },
        )
        
        # Add parent as a retrievable chunk too
        parent["metadata"]["chunk_type"] = "parent"
        parent["metadata"]["child_count"] = len(children)
        all_chunks.append(parent)
        all_chunks.extend(children)
    
    return all_chunks
```

### Chunking Anti-Patterns

❌ **Uniform 256-token chunks** — Too small for context, too many retrieval calls
❌ **No overlap** — Information at chunk boundaries is lost
❌ **Ignoring document structure** — Chunking mid-heading or mid-table
❌ **No metadata** — Can't trace retrieved chunks back to source
❌ **One strategy for all docs** — FAQs and research papers need different approaches
❌ **Forgetting about tables** — Tables need special handling (markdown or natural language)

---

## STAGE 3: EMBEDDINGS

### Embedding Model Selection

| Model | Dimensions | Context | Speed | Cost | Best For |
|-------|-----------|---------|-------|------|----------|
| `text-embedding-3-small` | 1536 | 8191 | Fast | $0.02/1M tokens | General purpose, cost-sensitive |
| `text-embedding-3-large` | 3072 | 8191 | Medium | $0.13/1M tokens | Higher accuracy, multilingual |
| `text-embedding-ada-002` | 1536 | 8191 | Fast | $0.10/1M tokens | Legacy, still widely used |
| `voyage-3` | 1024 | 32000 | Fast | $0.06/1M tokens | Long documents, code |
| `voyage-3-lite` | 512 | 32000 | Very fast | $0.02/1M tokens | Cost-sensitive, fast retrieval |
| `Cohere embed-v3` | 1024 | 512 | Medium | $0.10/1M tokens | Multilingual, semantic |
| `BGE-M3` (open) | 1024 | 8192 | Medium | Free (self-hosted) | Privacy-required, on-premise |
| `all-MiniLM-L6-v2` (open) | 384 | 256 | Very fast | Free (self-hosted) | Quick prototyping, small datasets |

### When to Use Which

```
Production, English-only → text-embedding-3-small (best cost/performance)
Production, multilingual → text-embedding-3-large or Cohere embed-v3
Privacy required (no API) → BGE-M3 (self-hosted)
Prototyping / small dataset → all-MiniLM-L6-v2 or text-embedding-3-small
Code search → voyage-3 or text-embedding-3-small
Long documents (>4k tokens) → voyage-3 (32k context) or chunk first
```

### Embedding Best Practices

```python
# Batch embeddings to reduce API calls
async def batch_embed(
    texts: list[str],
    model: str = "text-embedding-3-small",
    batch_size: int = 1000,
) -> list[list[float]]:
    """Embed texts in batches to maximize throughput."""
    embeddings = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        response = await client.embeddings.create(input=batch, model=model)
        embeddings.extend([e.embedding for e in response.data])
    return embeddings

# Normalize embeddings for cosine similarity (some vector DBs do this automatically)
import numpy as np

def normalize(embedding: list[float]) -> list[float]:
    vec = np.array(embedding)
    return (vec / np.linalg.norm(vec)).tolist()
```

---

## STAGE 4: VECTOR STORES

### Vector Store Comparison

| Store | Type | Best For | Scale | Hybrid Search | Managed |
|-------|------|----------|-------|---------------|---------|
| **ChromaDB** | Embedded | Development, prototyping | Small-Medium | Limited (add-on) | Self-hosted |
| **FAISS** | In-memory | Fast local search, large datasets | Large | No (external BM25 needed) | Self-hosted |
| **Qdrant** | Server | Production RAG systems | Large | ✅ Built-in (sparse + dense) | Self-hosted / Cloud |
| **Weaviate** | Server | Enterprise, multi-modal | Large | ✅ Built-in (BM25 + vector) | Self-hosted / Cloud |
| **Pinecone** | Managed | Production, zero-ops | Very Large | ✅ Sparse vectors | Fully managed |
| **pgvector** | PostgreSQL | Existing Postgres setups | Medium | ✅ With tsvector | Self-hosted |
| **Typesense** | Search engine | Full-text + vector search | Large | ✅ Native hybrid | Self-hosted / Cloud |
| **Milvus** | Distributed | Massive scale, multi-tenant | Very Large | Limited | Self-hosted / Cloud |

### Recommendation

| Situation | Use |
|-----------|-----|
| Starting out, learning RAG | ChromaDB (zero setup) |
| Production, moderate scale | Qdrant or pgvector |
| Production, large scale, want zero ops | Pinecone |
| Already using PostgreSQL | pgvector (add vector search to existing DB) |
| Need the best hybrid search | Typesense or Weaviate |
| Massive dataset (100M+ vectors) | Milvus or Pinecone |

### pgvector Setup (Recommended for Python/AI Services)

```python
# SQL schema for RAG with pgvector
CREATE_TABLE_SQL = """
-- Enable vector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Documents table (source tracking)
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source TEXT NOT NULL,
    title TEXT,
    doc_metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Chunks table (searchable units)
CREATE TABLE chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    embedding VECTOR(1536),  -- OpenAI embedding dimension
    chunk_metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Full-text search index (for hybrid search)
CREATE INDEX chunks_content_fts ON chunks 
USING GIN (to_tsvector('english', content));

-- Vector index (HNSW for approximate nearest neighbor)
CREATE INDEX chunks_embedding_idx ON chunks 
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

-- Combined search function
CREATE OR REPLACE FUNCTION hybrid_search(
    query_text TEXT,
    query_embedding VECTOR(1536),
    match_count INT DEFAULT 10,
    semantic_weight FLOAT DEFAULT 0.7,
    fulltext_weight FLOAT DEFAULT 0.3
)
RETURNS TABLE (
    chunk_id UUID,
    content TEXT,
    document_id UUID,
    semantic_score FLOAT,
    fulltext_score FLOAT,
    combined_score FLOAT
)
AS $$
BEGIN
    RETURN QUERY
    SELECT 
        c.id AS chunk_id,
        c.content,
        c.document_id,
        (1 - (c.embedding <=> query_embedding)) AS semantic_score,
        ts_rank_cd(to_tsvector('english', c.content), plainto_tsquery('english', query_text)) AS fulltext_score,
        (
            (1 - (c.embedding <=> query_embedding)) * semantic_weight +
            ts_rank_cd(to_tsvector('english', c.content), plainto_tsquery('english', query_text)) * fulltext_weight
        ) AS combined_score
    FROM chunks c
    ORDER BY combined_score DESC
    LIMIT match_count;
END;
$$ LANGUAGE plpgsql;
"""
```

---

## STAGE 5: QUERY TRANSFORMATION

### Why Transform Queries?

User queries are often:
- **Vague:** "How do I fix my thing?" (what thing?)
- **Complex:** "Compare the pricing of Product A and Product B, including discounts for annual plans" (multiple facts needed)
- **Conversational:** "And what about the enterprise tier?" (depends on previous context)

Raw user queries make terrible search queries.

### Query Transformation Strategies

**Strategy 1: Query Rewriting**
```python
REWRITE_PROMPT = """Rewrite this search query to be more specific and effective for semantic search.
Keep the core intent but make it more self-contained (no pronouns, no ambiguity).

Original query: "{query}"
Rewritten query:"""

# "And what about the enterprise tier?" → "What are the features and pricing of the enterprise tier?"
```

**Strategy 2: Query Decomposition (for complex questions)**
```python
DECOMPOSE_PROMPT = """Break this complex question into 2-4 simpler sub-questions that can be answered independently.
Each sub-question should retrieve different information.

Complex question: "{query}"

Sub-questions:
1."""

# "Compare pricing of A and B including discounts" →
# 1. "What is the pricing of Product A?"
# 2. "What is the pricing of Product B?"
# 3. "What discounts are available for annual plans?"
```

**Strategy 3: HyDE (Hypothetical Document Embedding)**
```python
HYPOTHETICAL_DOC_PROMPT = """Write a brief paragraph that would contain the answer to this question,
as if it appeared in a technical document. Be specific and factual.

Question: "{query}"

Answer paragraph:"""

# Embed the hypothetical answer, then search for similar documents.
# Works well when the query phrasing differs from document phrasing.
```

**Strategy 4: Multi-Query**
```python
MULTI_QUERY_PROMPT = """Generate 3 alternative phrasings of this search query to improve retrieval recall.
Each should capture a different aspect or use different terminology.

Original: "{query}"

Alternative queries:
1."""

# Search with all 4 queries, merge results, deduplicate.
```

### When to Use Each Strategy

| Query Type | Strategy | Why |
|-----------|----------|-----|
| Short, vague | Rewrite | Adds specificity |
| Contains pronouns | Rewrite + context from conversation history | Resolves references |
| Multi-faceted | Decompose | Retrieves each facet separately |
| Technical jargon | Multi-query | Captures synonyms and alternate terms |
| Expected answer format known | HyDE | Bridges vocabulary gap |
| Simple, direct | No transformation needed | Don't over-engineer |

---

## STAGE 6: RETRIEVAL

### Retrieval Strategies

**Cosine Similarity (Semantic)**
- Best for: Meaning-based search, conceptually similar but differently worded content
- Vector DB default, works well for most cases
- Fails on: Exact keyword matches, proper nouns, codes/IDs

**BM25 (Keyword)**
- Best for: Exact matches, names, codes, technical terms, specific phrases
- Fast, well-understood, no embedding cost
- Fails on: Paraphrased content, conceptual similarity

**Hybrid (Semantic + Keyword)**
- Best for: Production systems, maximizing recall
- Combine scores with weighted average
- Default recommendation: 70% semantic, 30% keyword
- Tune weights based on your data and queries

**Maximal Marginal Relevance (MMR)**
- Best for: Reducing redundancy in results
- Balances relevance with diversity
- Returns varied results instead of 5 near-identical chunks

### Retrieval Implementation (Qdrant Example)

```python
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Filter, FieldCondition, MatchValue,
    FusionQuery, Fusion, DenseVectorQuery, SparseVectorQuery
)

client = QdrantClient(url="http://localhost:6333")

def hybrid_search(
    query: str,
    query_embedding: list[float],
    top_k: int = 10,
    semantic_weight: float = 0.7,
    filters: Optional[dict] = None,
) -> list[dict]:
    """Hybrid search combining dense (semantic) and sparse (keyword) retrieval."""
    
    qdrant_filter = None
    if filters:
        conditions = [
            FieldCondition(key=k, match=MatchValue(value=v))
            for k, v in filters.items()
        ]
        qdrant_filter = Filter(must=conditions)
    
    results = client.query_points(
        collection_name="documents",
        query=FusionQuery(
            fusion=Fusion.RRF,  # Reciprocal Rank Fusion
            dense=DenseVectorQuery(
                vector=query_embedding,
                limit=top_k,
            ),
        ),
        limit=top_k,
        query_filter=qdrant_filter,
    ).points
    
    return [
        {
            "id": r.id,
            "content": r.payload.get("content", ""),
            "score": r.score,
            "metadata": r.payload.get("metadata", {}),
        }
        for r in results
    ]
```

---

## STAGE 7: RE-RANKING

### Why Re-rank?

Vector search returns results based on embedding similarity — a single signal. Re-ranking applies a more expensive but more accurate model to reorder results.

### Re-Ranking Models

| Model | Type | Cost | Performance | Best For |
|-------|------|------|-------------|----------|
| **Cohere Rerank (v3.5)** | API | $1/1000 searches | Excellent | Production, easy integration |
| **Cross-encoder (MS MARCO)** | Open source | Free (self-hosted) | Good | Privacy-required, moderate scale |
| **BGE-Reranker** | Open source | Free (self-hosted) | Very good | Multilingual, production |
| **Jina Reranker** | API | Free tier available | Good | Cost-sensitive production |
| **LLM-as-judge** | API | Per-token cost | Variable | When you need reasoning-based ranking |

### Re-Ranking Pipeline

```python
import cohere

co = cohere.Client("API_KEY")

def rerank_results(
    query: str,
    documents: list[str],
    top_k: int = 5,
    model: str = "rerank-v3.5",
) -> list[dict]:
    """Re-rank retrieved documents using a cross-encoder model."""
    response = co.rerank(
        model=model,
        query=query,
        documents=documents,
        top_n=top_k,
    )
    
    return [
        {
            "index": r.index,
            "relevance_score": r.relevance_score,
            "document": documents[r.index],
        }
        for r in response.results
    ]

# Full retrieval pipeline: embed → search → rerank → context
def full_retrieval_pipeline(
    query: str,
    query_embedding: list[float],
    initial_k: int = 20,  # Retrieve more than needed
    final_k: int = 5,      # Keep only the best after re-ranking
) -> str:
    """Complete retrieval pipeline: search → rerank → assemble context."""
    
    # Step 1: Hybrid search (get more candidates)
    candidates = hybrid_search(query, query_embedding, top_k=initial_k)
    
    # Step 2: Re-rank
    documents = [c["content"] for c in candidates]
    reranked = rerank_results(query, documents, top_k=final_k)
    
    # Step 3: Assemble context with sources
    context_parts = []
    for r in reranked:
        orig = candidates[r["index"]]
        source = orig["metadata"].get("source", "unknown")
        context_parts.append(f"[Source: {source}]\n{r['document']}")
    
    return "\n\n---\n\n".join(context_parts)
```

---

## STAGE 8: CONTEXT ASSEMBLY & GENERATION

### Context Window Management

```
Context budget = Model context limit - System prompt - Output tokens - Safety margin

Example (Claude Haiku, 200k context):
- System prompt: ~500 tokens
- Output budget: ~500 tokens
- Safety margin: ~1000 tokens
- Available for context: ~198,000 tokens (practically use 5,000-10,000)
```

### Context Assembly Rules

```python
def assemble_context(
    reranked_chunks: list[dict],
    max_context_tokens: int = 4000,
) -> str:
    """Assemble context from reranked chunks, respecting token budget."""
    
    assembled = []
    current_tokens = 0
    
    for chunk in reranked_chunks:
        chunk_tokens = chunk["token_estimate"]
        if current_tokens + chunk_tokens > max_context_tokens:
            break
        
        source = chunk["metadata"].get("source", "unknown")
        page = chunk["metadata"].get("page", "")
        section = chunk["metadata"].get("section", "")
        
        header = f"[{source}"
        if page:
            header += f", p.{page}"
        if section:
            header += f", {section}"
        header += "]"
        
        assembled.append(f"{header}\n{chunk['content']}")
        current_tokens += chunk_tokens
    
    return "\n\n".join(assembled)
```

### RAG Generation Prompt

```python
RAG_GENERATION_PROMPT = """You are a helpful assistant answering questions based on provided context.

## Rules
1. Answer ONLY using the provided context. If the context is insufficient, say so clearly.
2. Cite your sources by referencing the [Source: ...] tags.
3. If multiple sources conflict, mention the conflict.
4. Be concise but complete. Prioritize accuracy over completeness.
5. Never fabricate information. If unsure, state your uncertainty.

## Context
{context}

## Question
{question}

## Answer
"""
```

---

## EVALUATION

### RAG Evaluation Framework

Evaluate on THREE dimensions:

**1. Retrieval Quality** — Are we finding the right chunks?
```python
def evaluate_retrieval(
    query: str,
    retrieved_chunks: list[dict],
    expected_chunk_ids: list[str],
) -> dict:
    """Evaluate retrieval using precision, recall, and MRR."""
    retrieved_ids = [c["id"] for c in retrieved_chunks]
    
    # Precision: % of retrieved chunks that are relevant
    relevant_retrieved = set(retrieved_ids) & set(expected_chunk_ids)
    precision = len(relevant_retrieved) / len(retrieved_ids) if retrieved_ids else 0
    
    # Recall: % of relevant chunks that were retrieved
    recall = len(relevant_retrieved) / len(expected_chunk_ids) if expected_chunk_ids else 0
    
    # MRR (Mean Reciprocal Rank): position of first relevant result
    mrr = 0
    for i, rid in enumerate(retrieved_ids):
        if rid in expected_chunk_ids:
            mrr = 1 / (i + 1)
            break
    
    return {"precision": precision, "recall": recall, "mrr": mrr}
```

**2. Answer Quality** — Is the generated answer correct?
```python
def evaluate_answer(
    question: str,
    generated_answer: str,
    expected_answer: str,
    context: str,
) -> dict:
    """Evaluate generated answer for faithfulness and correctness."""
    
    checks = {
        "faithfulness": None,  # Does the answer stick to the context?
        "correctness": None,    # Is the answer factually correct?
        "completeness": None,   # Does it cover the key points?
    }
    
    # Use LLM-as-judge for evaluation
    eval_prompt = f"""Evaluate this RAG answer on a scale of 1-5 for each criterion.
Be strict. A score of 5 means perfect. 1 means completely failed.

Question: {question}
Context: {context}
Generated Answer: {generated_answer}
Expected Answer: {expected_answer}

Evaluate:
1. FAITHFULFULNESS: Does the answer only use information from the context? (1-5)
2. CORRECTNESS: Does the answer match the expected answer? (1-5)
3. COMPLETENESS: Does the answer cover all key points? (1-5)

Respond in JSON: {{"faithfulness": N, "correctness": N, "completeness": N, "explanation": "..."}}
"""
    
    result = call_llm([{"role": "user", "content": eval_prompt}])
    return json.loads(result["choices"][0]["message"]["content"])
```

**3. End-to-End Quality** — Does the whole pipeline work?
```python
# Build an evaluation dataset with 20-50 real user questions
EVAL_DATASET = [
    {
        "question": "What is the refund policy for electronics?",
        "expected_answer_keywords": ["30 days", "original receipt", "undamaged"],
        "expected_sources": ["returns-policy.pdf", "terms-of-service.pdf"],
        "difficulty": "easy",
    },
    {
        "question": "How does the annual billing discount work with the enterprise plan?",
        "expected_answer_keywords": ["20%", "annual", "enterprise", "prepaid"],
        "expected_sources": ["pricing.md"],
        "difficulty": "hard",
    },
]

# Run evaluation on the full dataset and track metrics over time
```

### RAG Anti-Patterns (FINAL WARNING)

❌ Don't skip evaluation. If you haven't tested with real queries, your RAG probably fails on edge cases.
❌ Don't use a single retrieval method. Hybrid search is the minimum for production.
❌ Don't stuff too much context. More context ≠ better answers. Quality over quantity.
❌ Don't trust embeddings for everything. They miss exact matches and proper nouns.
❌ Don't forget about the query. Transform it before searching.
❌ Don't deploy without monitoring. Track retrieval quality, latency, and cost continuously.
