from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import notes, qa, config, auth
from app.services.embedding_service import EmbeddingService
from app.database import create_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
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
app.include_router(config.router, prefix="/api")
app.include_router(auth.router, prefix="/api")


@app.get("/")
async def root():
    return {"message": "Note Assistant API", "status": "running"}


@app.get("/health")
async def health():
    from app.services.search_cache import SearchCache
    from app.services.config_service import ConfigService
    from app.services.session_manager import SessionManager
    ready = EmbeddingService().is_ready()
    return {
        "status": "healthy" if ready else "starting",
        "model_loaded": ready,
        "cache_entries": SearchCache().size(),
        "active_sessions": SessionManager().active_sessions(),
        "config": ConfigService().get()
    }