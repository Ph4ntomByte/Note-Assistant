# Note Assistant

An AI-powered personal knowledge management system built as a university thesis project. Upload documents, search them semantically, and ask natural language questions answered directly from your own notes using a RAG pipeline.


[![coverage report](https://szofttech.inf.elte.hu/gnn/thesis/suleymanov-rauf/badges/master/coverage.svg)](https://szofttech.inf.elte.hu/gnn/thesis/suleymanov-rauf/-/commits/master)

## Features

- Upload PDF, TXT, and Markdown files
- Semantic search using sentence embeddings (all-MiniLM-L6-v2)
- Keyword search with tag filtering
- RAG-powered Q&A — answers grounded in your documents with source references
- Note summarisation (single and multiple notes)
- User accounts with JWT authentication — notes persist across sessions
- Guest mode — try the app without registering (session only)
- Configurable chunking settings with one-click reprocess
- Dark mode

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 16, TypeScript, Tailwind CSS v4 |
| Backend | FastAPI, Python 3.9, uvicorn |
| Database | PostgreSQL 15 + pgvector (vector similarity search) |
| Embeddings | SentenceTransformers `all-MiniLM-L6-v2` (384-dim, runs locally) |
| Auth | JWT (python-jose) + bcrypt |
| Infrastructure | Docker Compose |

## Getting Started

### Prerequisites

- Docker Desktop
- Python 3.9+
- Node.js 18+

### 1. Start the database

```bash
docker-compose up -d
```

### 2. Start the backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create `backend/.env`:

```
DATABASE_URL=postgresql://noteuser:notepass@localhost:5432/notedb
JWT_SECRET_KEY=change-this-to-a-random-string
```

```bash
uvicorn main:app --reload
```

Tables are created automatically on first start. The embedding model (~90 MB) downloads on first run.

### 3. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## API Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Login and receive JWT |
| POST | `/api/notes/upload` | Upload files (multipart) |
| GET | `/api/notes/` | List all notes |
| GET | `/api/notes/{id}` | Get note |
| DELETE | `/api/notes/{id}` | Delete note |
| PATCH | `/api/notes/{id}/title` | Rename note |
| PATCH | `/api/notes/{id}/tags` | Update tags |
| GET | `/api/notes/search/keyword/{q}` | Keyword search |
| GET | `/api/notes/search/semantic/{q}` | Semantic search (`?k=5`) |
| POST | `/api/qa/ask` | RAG Q&A |
| GET | `/api/qa/summarize/{id}` | Summarise note |
| GET | `/api/config/` | Get chunk settings |
| PATCH | `/api/config/` | Update chunk settings |

## Running Tests

```bash
cd backend
pytest tests/ --cov=app --cov-report=term-missing
```

## Project Structure

```
thesis/
├── docker-compose.yml
├── init.sql
├── frontend/app/
│   ├── upload/ notes/ search/ ask/ settings/ login/ register/
│   ├── lib/api.ts          # JWT-aware HTTP client
│   └── components/
└── backend/
    ├── main.py
    ├── app/
    │   ├── api/            # notes.py, qa.py, auth.py, config.py, deps.py
    │   ├── services/       # NoteService, NotesStorage, EmbeddingService, RAGService...
    │   ├── models.py       # SQLAlchemy ORM (User, Note, Chunk)
    │   └── database.py
    └── tests/
```
