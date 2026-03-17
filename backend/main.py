from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import notes, qa
from app.services.embedding_service import EmbeddingService

@asynccontextmanager
async def lifespan(app: FastAPI):
    EmbeddingService().load_model()
    yield

app = FastAPI(title="Note Assistant API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(notes.router, prefix="/api")
app.include_router(qa.router, prefix="/api")

@app.get("/")
async def root():
    return {"message": "Note Assistant API", "status": "running"}

@app.get("/health")
async def health():
    ready = EmbeddingService().is_ready()
    return {
        "status": "healthy" if ready else "starting",
        "model_loaded": ready
    }