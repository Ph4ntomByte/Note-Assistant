import pytest
import io
import numpy as np
from unittest.mock import MagicMock, AsyncMock, patch
from fastapi.testclient import TestClient
from app.services.guest_storage import GuestStorage
from app.services.vector_store import VectorStore
from app.services.note_service import NoteService
from app.services.embedding_service import EmbeddingService
from app.api.deps import get_note_service

MOCK_NOTE = {
    "id": "test-note-123",
    "title": "test-document",
    "content": "This is the content of the test document.",
    "file_type": "txt",
    "size": 42,
    "upload_date": "2026-01-01T00:00:00",
    "tags": ["test"],
    "chunks": ["This is the content of the test document."]
}


@pytest.fixture
def client(tmp_data_dir):
    GuestStorage._sessions = {}
    EmbeddingService._instance = None
    EmbeddingService._model = None
    EmbeddingService._ready = False

    storage = GuestStorage(session_id="test")
    storage.add("test-note-123", {**MOCK_NOTE})

    store = VectorStore(session_id="test")
    store.save_index = MagicMock()
    store.add_vectors = MagicMock()
    store.remove_vectors_by_note_id = MagicMock()
    store.search = MagicMock(return_value=[])

    embed = EmbeddingService()
    embed._model = MagicMock()
    embed.encode = MagicMock(return_value=np.random.rand(1, 384).astype("float32"))
    embed.encode_single = MagicMock(return_value=np.random.rand(384).astype("float32"))
    EmbeddingService._ready = True

    svc = NoteService(storage=storage, vector_store=store)
    svc.embedding_service = embed

    from main import app
    app.dependency_overrides[get_note_service] = lambda: svc
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_get_all_notes_returns_200(client):
    res = client.get("/api/notes/")
    assert res.status_code == 200


def test_get_all_notes_returns_list(client):
    res = client.get("/api/notes/")
    assert isinstance(res.json(), list)


def test_get_all_notes_returns_expected_fields(client):
    res = client.get("/api/notes/")
    note = res.json()[0]
    assert "id" in note
    assert "title" in note
    assert "content" in note


def test_get_note_by_id_returns_200(client):
    res = client.get("/api/notes/test-note-123")
    assert res.status_code == 200


def test_get_note_by_id_returns_correct_note(client):
    res = client.get("/api/notes/test-note-123")
    assert res.json()["id"] == "test-note-123"


def test_get_note_not_found_returns_404(client):
    res = client.get("/api/notes/nonexistent-id")
    assert res.status_code == 404


def test_upload_note_returns_200(client):
    with patch("app.utils.file_processor.process_file", new=AsyncMock(return_value="file content")):
        file = io.BytesIO(b"hello world")
        res = client.post("/api/notes/upload", files={"files": ("note.txt", file, "text/plain")})
        assert res.status_code == 200


def test_upload_note_returns_list(client):
    with patch("app.utils.file_processor.process_file", new=AsyncMock(return_value="file content")):
        file = io.BytesIO(b"hello world")
        res = client.post("/api/notes/upload", files={"files": ("note.txt", file, "text/plain")})
        assert isinstance(res.json(), list)


def test_upload_unsupported_file_type_returns_400(client):
    file = io.BytesIO(b"some content")
    res = client.post("/api/notes/upload", files={"files": ("note.docx", file, "application/octet-stream")})
    assert res.status_code == 400


def test_upload_with_tags(client):
    with patch("app.utils.file_processor.process_file", new=AsyncMock(return_value="file content")):
        file = io.BytesIO(b"hello world")
        res = client.post(
            "/api/notes/upload",
            files={"files": ("note.txt", file, "text/plain")},
            data={"tags": '["ml", "lecture"]'}
        )
        assert res.status_code == 200


def test_delete_note_returns_200(client):
    res = client.delete("/api/notes/test-note-123")
    assert res.status_code == 200


def test_delete_note_returns_message(client):
    res = client.delete("/api/notes/test-note-123")
    assert "message" in res.json()


def test_delete_nonexistent_note_returns_404(client):
    res = client.delete("/api/notes/nonexistent-id")
    assert res.status_code == 404


def test_update_tags_returns_200(client):
    res = client.patch("/api/notes/test-note-123/tags", json={"tags": ["ml", "lecture"]})
    assert res.status_code == 200


def test_update_tags_note_not_found_returns_404(client):
    res = client.patch("/api/notes/nonexistent-id/tags", json={"tags": ["ml"]})
    assert res.status_code == 404


def test_keyword_search_returns_200(client):
    res = client.get("/api/notes/search/keyword/test")
    assert res.status_code == 200


def test_keyword_search_returns_list(client):
    res = client.get("/api/notes/search/keyword/test")
    assert isinstance(res.json(), list)


def test_keyword_search_with_tag_filter(client):
    res = client.get("/api/notes/search/keyword/test?tags=ml")
    assert res.status_code == 200


def test_semantic_search_returns_200(client):
    res = client.get("/api/notes/search/semantic/test")
    assert res.status_code == 200


def test_semantic_search_returns_results_key(client):
    res = client.get("/api/notes/search/semantic/test")
    assert "results" in res.json()


def test_semantic_search_returns_query_key(client):
    res = client.get("/api/notes/search/semantic/test")
    assert "query" in res.json()


def test_semantic_search_returns_total_results_key(client):
    res = client.get("/api/notes/search/semantic/test")
    assert "total_results" in res.json()


def test_semantic_search_k_validation_too_low(client):
    res = client.get("/api/notes/search/semantic/test?k=0")
    assert res.status_code == 422


def test_semantic_search_k_validation_too_high(client):
    res = client.get("/api/notes/search/semantic/test?k=21")
    assert res.status_code == 422


def test_health_returns_200(client):
    res = client.get("/health")
    assert res.status_code == 200


def test_health_returns_status_field(client):
    res = client.get("/health")
    assert "status" in res.json()


def test_health_returns_model_loaded_field(client):
    res = client.get("/health")
    assert "model_loaded" in res.json()