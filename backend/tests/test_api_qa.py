import pytest
import numpy as np
from unittest.mock import MagicMock, AsyncMock
from fastapi.testclient import TestClient
from app.services.guest_storage import GuestStorage
from app.services.vector_store import VectorStore
from app.services.note_service import NoteService
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.api.deps import get_note_service

MOCK_NOTE = {
    "id": "test-note-123",
    "title": "Lecture Notes",
    "content": "Gradient descent is an optimization algorithm.",
    "file_type": "txt",
    "size": 46,
    "upload_date": "2026-01-01T00:00:00",
    "tags": [],
    "chunks": ["Gradient descent is an optimization algorithm."]
}


@pytest.fixture
def client(tmp_data_dir):
    GuestStorage._sessions = {}
    EmbeddingService._instance = None
    EmbeddingService._model = None
    EmbeddingService._ready = False
    LLMService._instance = None

    storage = GuestStorage(session_id="test")
    storage.add("test-note-123", {**MOCK_NOTE})

    store = VectorStore(session_id="test")
    store.save_index = MagicMock()
    store.search = MagicMock(return_value=[("test-note-123_chunk_0", 0.88)])

    embed = EmbeddingService()
    embed._model = MagicMock()
    embed.encode_single = MagicMock(return_value=np.random.rand(384).astype("float32"))
    EmbeddingService._ready = True

    llm = LLMService()
    llm.answer_question = AsyncMock(return_value="Some answer.")
    llm.summarize_note = AsyncMock(return_value="Some summary.")
    llm.summarize_multiple_notes = AsyncMock(return_value="Combined summary.")

    svc = NoteService(storage=storage, vector_store=store)
    svc.embedding_service = embed

    from main import app
    app.dependency_overrides[get_note_service] = lambda: svc
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_ask_returns_200(client):
    res = client.post("/api/qa/ask", json={"question": "What is gradient descent?", "k": 3})
    assert res.status_code == 200


def test_ask_missing_question_returns_422(client):
    res = client.post("/api/qa/ask", json={})
    assert res.status_code == 422


def test_ask_returns_answer_key(client):
    res = client.post("/api/qa/ask", json={"question": "What is gradient descent?"})
    assert "answer" in res.json()


def test_ask_returns_sources_key(client):
    res = client.post("/api/qa/ask", json={"question": "What is gradient descent?"})
    assert "sources" in res.json()


def test_ask_returns_confidence_key(client):
    res = client.post("/api/qa/ask", json={"question": "What is gradient descent?"})
    assert "confidence" in res.json()


def test_ask_no_chunks_returns_fallback(client):
    from app.services.vector_store import VectorStore
    svc = client.app.dependency_overrides[get_note_service]()
    svc.vector_store.search.return_value = []
    res = client.post("/api/qa/ask", json={"question": "unrelated"})
    assert res.status_code == 200
    assert "answer" in res.json()


def test_ask_default_k(client):
    res = client.post("/api/qa/ask", json={"question": "test question"})
    assert res.status_code == 200


def test_ask_custom_k(client):
    res = client.post("/api/qa/ask", json={"question": "test question", "k": 10})
    assert res.status_code == 200


def test_summarize_returns_200(client):
    res = client.get("/api/qa/summarize/test-note-123")
    assert res.status_code == 200


def test_summarize_returns_summary_key(client):
    res = client.get("/api/qa/summarize/test-note-123")
    assert "summary" in res.json()


def test_summarize_returns_note_id_key(client):
    res = client.get("/api/qa/summarize/test-note-123")
    assert res.json()["note_id"] == "test-note-123"


def test_summarize_not_found_returns_404(client):
    res = client.get("/api/qa/summarize/nonexistent-id")
    assert res.status_code == 404


def test_summarize_calls_llm(client):
    res = client.get("/api/qa/summarize/test-note-123")
    assert res.status_code == 200
    svc = client.app.dependency_overrides[get_note_service]()
    LLMService().summarize_note.assert_called()


def test_summarize_multiple_returns_200(client):
    res = client.post("/api/qa/summarize-multiple", json={"note_ids": ["test-note-123"]})
    assert res.status_code == 200


def test_summarize_multiple_returns_summary_key(client):
    res = client.post("/api/qa/summarize-multiple", json={"note_ids": ["test-note-123"]})
    assert "summary" in res.json()


def test_summarize_multiple_returns_notes_count(client):
    res = client.post("/api/qa/summarize-multiple", json={"note_ids": ["test-note-123"]})
    assert res.json()["notes_count"] == 1


def test_summarize_multiple_not_found_returns_404(client):
    res = client.post("/api/qa/summarize-multiple", json={"note_ids": ["nonexistent"]})
    assert res.status_code == 404


def test_summarize_multiple_missing_body_returns_422(client):
    res = client.post("/api/qa/summarize-multiple", json={})
    assert res.status_code == 422


def test_summarize_multiple_calls_llm(client):
    res = client.post("/api/qa/summarize-multiple", json={"note_ids": ["test-note-123"]})
    assert res.status_code == 200
    LLMService().summarize_multiple_notes.assert_called()