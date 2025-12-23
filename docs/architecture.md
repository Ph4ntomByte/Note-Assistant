# Note Assistant

## Overview
The architecture of the Note Assistant: The system enables upload and ingestion of notes (MD/TXT/PDF), semantic indexing, relationship discovery, and conversational retrieval

![Alt text](diagrams/architecture.svg)

## Components
1. **Frontend**  
   - Purpose: file upload, query input, results UI, graph visualization
   - Tech: Streamlit or Next.js

2. **Backend API (FastAPI)**  
   - Purpose: expose ingestion, search, graph, and chat endpoints
   - Key endpoints: `/upload`, `/search`, `/graph`, `/chat`

3. **File Processor**  
   - Purpose: extract text and metadata from MD/TXT/PDF and split into sections/chunks

4. **Embedding Service**  
   - Purpose: convert text chunks into vector embeddings
   - Model: `sentence-transformers/all-MiniLM-L6-v2`

5. **Vector Store / Index**  
   - Purpose: store embeddings and enable k-NN search.  
   - Prototype: FAISS (local). Production option: pgvector or Milvus

6. **Note Relationship Graph**  
   - Purpose: store similarity edges
   - Backend: NetworkX in-memory or persist as edges in Postgres

7. **LLM Orchestrator**  
   - Purpose: accept queries, call search tools, summarize, and synthesize answers with citations

8. **Optional: Web Search Adapter**  
   - Purpose: external web retrieval when local notes lack coverage.


## Data flow
![Alt text](diagrams/sequence.svg)

## Persistence & Storage
- Postgres

## Scalability & Performance notes
- Use FAISS indexes with IVF + PQ for large corpora
- Shard indexes or move to managed vector DB for >100k chunks
- Cache frequent queries and precompute graph neighbors

## Testing & Acceptance Criteria
- Ingestion: supports MD/DOCX/PDF; stores sections with metadata
- Embeddings: nearest neighbor test returns relevant sections for 80% of curated queries
- Chat: agent can fetch and cite at least 2 notes for a composite question in prototype

## Files in this folder
- `/docs/diagrams/architecture.svg`
- `/docs/diagrams/sequence.svg`
