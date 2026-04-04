import pytest
import numpy as np
from unittest.mock import MagicMock, AsyncMock
from fastapi.testclient import TestClient
from app.services.guest_storage import GuestStorage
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
    "chunks": ["Gradient descent is an optimization algorithm."],
}


@pytest.fixture
def client(tmp_data_dir):
    GuestStorage._sessions = {}
    EmbeddingService._instance = None
    EmbeddingService._model = None
    EmbeddingService._ready = False
    LLMService._instance = None

    storage = GuestStorage(session_id="test")
    note_with_embeddings = {**MOCK_NOTE, "embeddings": [np.random.rand(384).astype("float32")]}
    storage.add("test-note-123", note_with_embeddings)

    embed = EmbeddingService()
    embed._model = MagicMock()
    embed.encode_single = MagicMock(return_value=np.random.rand(384).astype("float32"))
    EmbeddingService._ready = True

    llm = LLMService()
    llm.answer_question = AsyncMock(return_value="Some answer.")
    llm.summarize_note = AsyncMock(return_value="Some summary.")
    llm.summarize_multiple_notes = AsyncMock(return_value="Combined summary.")

    svc = NoteService(storage=storage)
    svc.embedding_service = embed

    from main import app
    app.dependency_overrides[get_note_service] = lambda: svc
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_ask_returns_200(client):
    assert client.post("/api/qa/ask",
                       json={"question": "What is gradient descent?", "k": 3}).status_code == 200


def test_ask_missing_question_returns_422(client):
    assert client.post("/api/qa/ask", json={}).status_code == 422


def test_ask_returns_answer_key(client):
    assert "answer" in client.post("/api/qa/ask",
                                   json={"question": "What is gradient descent?"}).json()


def test_ask_returns_sources_key(client):
    assert "sources" in client.post("/api/qa/ask",
                                    json={"question": "What is gradient descent?"}).json()


def test_ask_returns_confidence_key(client):
    assert "confidence" in client.post("/api/qa/ask",
                                       json={"question": "What is gradient descent?"}).json()


def test_ask_no_chunks_returns_fallback(client):
    res = client.post("/api/qa/ask", json={"question": "unrelated question with no match xyz"})
    assert res.status_code == 200
    assert "answer" in res.json()


def test_ask_default_k(client):
    assert client.post("/api/qa/ask", json={"question": "test question"}).status_code == 200


def test_ask_custom_k(client):
    assert client.post("/api/qa/ask",
                       json={"question": "test question", "k": 10}).status_code == 200


def test_summarize_returns_200(client):
    assert client.get("/api/qa/summarize/test-note-123").status_code == 200


def test_summarize_returns_summary_key(client):
    assert "summary" in client.get("/api/qa/summarize/test-note-123").json()


def test_summarize_returns_note_id_key(client):
    assert client.get("/api/qa/summarize/test-note-123").json()["note_id"] == "test-note-123"


def test_summarize_not_found_returns_404(client):
    assert client.get("/api/qa/summarize/nonexistent-id").status_code == 404


def test_summarize_calls_llm(client):
    client.get("/api/qa/summarize/test-note-123")
    LLMService().summarize_note.assert_called()


def test_summarize_multiple_returns_200(client):
    assert client.post("/api/qa/summarize-multiple",
                       json={"note_ids": ["test-note-123"]}).status_code == 200


def test_summarize_multiple_returns_summary_key(client):
    assert "summary" in client.post("/api/qa/summarize-multiple",
                                    json={"note_ids": ["test-note-123"]}).json()


def test_summarize_multiple_returns_notes_count(client):
    res = client.post("/api/qa/summarize-multiple", json={"note_ids": ["test-note-123"]})
    assert res.json()["notes_count"] == 1


def test_summarize_multiple_not_found_returns_404(client):
    assert client.post("/api/qa/summarize-multiple",
                       json={"note_ids": ["nonexistent"]}).status_code == 404


def test_summarize_multiple_missing_body_returns_422(client):
    assert client.post("/api/qa/summarize-multiple", json={}).status_code == 422


def test_summarize_multiple_calls_llm(client):
    client.post("/api/qa/summarize-multiple", json={"note_ids": ["test-note-123"]})
    LLMService().summarize_multiple_notes.assert_called()