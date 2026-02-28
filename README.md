# Note Assistant

A thesis project — an AI-powered web app that processes uploaded documents and enables semantic search and Q&A over your notes using a RAG (Retrieval Augmented Generation) pipeline.

## Features

- Upload documents (PDF, TXT, Markdown)
- Keyword and semantic search across your notes
- AI-powered Q&A — ask questions, get answers grounded in your documents
- Note summarization (single or multiple notes)
- Auto-converted Markdown rendering

## Architecture

```
Frontend (Next.js :3000)  →  Backend API (FastAPI :8000)
    Upload files              /api/notes/upload
                              ├─ file_processor.py  (PDF/TXT/MD → text)
                              ├─ chunking_service.py (500-char chunks, 50-char overlap)
                              ├─ embedding_service.py (OpenAI text-embedding-3-small → 1536-dim)
                              └─ vector_store.py (cosine similarity, persisted as data/vector_store.pkl)
    Search notes              /api/notes/search/keyword/{query}
                              /api/notes/search/semantic/{query}?k=5
    Ask questions             /api/qa/ask  (RAG: retrieve chunks → GPT-4o-mini)
    Summarize                 /api/qa/summarize/{note_id}
```

## Tech Stack

| Layer            | Technology                                                      |
| ---------------- | --------------------------------------------------------------- |
| Frontend         | Next.js 16, React 19, TypeScript, Tailwind CSS 4                |
| Backend          | FastAPI 0.109, Python 3, Uvicorn                                |
| AI/ML            | OpenAI API (GPT-4o-mini + text-embedding-3-small), scikit-learn |
| Document parsing | PyPDF2, Markdown lib                                            |
| Persistence      | In-memory + pickle (no DB)                                      |

## Getting Started

### Prerequisites

- Node.js (for the frontend)
- Python 3 (for the backend)
- An OpenAI API key

### Backend

```bash
cd backend
pip install -r requirements.txt
```

Create a `.env` file in `/backend`:

```
OPENAI_API_KEY=your_key_here
```

Start the server:

```bash
uvicorn main:app --reload
```

Backend runs on `http://localhost:8000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:3000`.

## API Endpoints

| Method | Path                             | Description                       |
| ------ | -------------------------------- | --------------------------------- |
| POST   | `/api/notes/upload`              | Upload files (multipart)          |
| GET    | `/api/notes/`                    | List all notes                    |
| GET    | `/api/notes/{id}`                | Get note (MD auto-converted HTML) |
| DELETE | `/api/notes/{id}`                | Delete note + embeddings          |
| GET    | `/api/notes/search/keyword/{q}`  | Keyword search                    |
| GET    | `/api/notes/search/semantic/{q}` | Semantic search (`?k=5`)          |
| POST   | `/api/qa/ask`                    | RAG Q&A `{question, k}`           |
| GET    | `/api/qa/summarize/{id}`         | Summarize note                    |
| POST   | `/api/qa/summarize-multiple`     | Summarize notes `{note_ids}`      |

## Project Structure

```
thesis/
├── frontend/          # Next.js app
│   └── app/
│       ├── lib/       # API client + TypeScript types
│       └── components/
│           ├── upload/
│           └── notes/
└── backend/           # FastAPI app
    ├── app/
    │   ├── api/       # Route handlers (notes.py, qa.py)
    │   └── services/  # Business logic
    │       ├── note_service.py
    │       ├── rag_service.py
    │       ├── vector_store.py
    │       ├── llm_service.py
    │       └── embedding_service.py
    └── data/          # Pickle-persisted vector store
```

## Author

Suleymanov Rauf
