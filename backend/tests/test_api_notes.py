import pytest
import io
import numpy as np
from unittest.mock import MagicMock, patch, AsyncMock
from fastapi.testclient import TestClient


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


def make_client(storage_get=None, storage_get_all=None, storage_delete=True, storage_update_tags=None):
    with patch("app.services.embedding_service.EmbeddingService._model", create=True), \
         patch("app.services.vector_store.VectorStore._vectors", [], create=True), \
         patch("app.services.vector_store.VectorStore._id_map", {}, create=True):

        from app.services.notes_storage import NotesStorage
        from app.services.vector_store import VectorStore
        from app.services.embedding_service import EmbeddingService

        storage = NotesStorage()
        storage._notes = {"test-note-123": MOCK_NOTE}

        store = VectorStore()
        store._vectors = []
        store._id_map = {}
        store.save_index = MagicMock()

        embed = EmbeddingService()
        embed._model = MagicMock()
        embed._model.encode = MagicMock(
            return_value=np.random.rand(1, 384).astype("float32")
        )
        EmbeddingService._ready = True

        from main import app
        return TestClient(app)


@pytest.fixture
def client():
    return make_client()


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