import pytest
import io
import os
import numpy as np
from unittest.mock import MagicMock, AsyncMock, patch
from fastapi.testclient import TestClient
from app.services.guest_storage import GuestStorage
from app.services.note_service import NoteService
from app.services.embedding_service import EmbeddingService
from app.api.deps import get_note_service

MOCK_NOTE = {
    "id": "test-note-123",
    "title": "test-document",
    "content": "# Heading\nSome markdown content here.",
    "file_type": "md",
    "size": 42,
    "upload_date": "2026-01-01T00:00:00",
    "tags": ["test"],
    "chunks": ["Some markdown content here."],
}

PDF_NOTE = {
    "id": "pdf-note-456",
    "title": "pdf-document",
    "content": "PDF content here.",
    "file_type": "pdf",
    "size": 1024,
    "upload_date": "2026-01-01T00:00:00",
    "tags": [],
    "chunks": ["PDF content here."],
    "file_path": None,
}


@pytest.fixture
def client(tmp_data_dir):
    os.makedirs("data/uploads", exist_ok=True)
    GuestStorage._sessions = {}
    EmbeddingService._instance = None
    EmbeddingService._model = None
    EmbeddingService._ready = False

    storage = GuestStorage(session_id="test")
    storage.add("test-note-123", {**MOCK_NOTE, "embeddings": [np.random.rand(384).astype("float32")]})
    storage.add("pdf-note-456", {**PDF_NOTE, "embeddings": [np.random.rand(384).astype("float32")]})

    embed = EmbeddingService()
    embed._model = MagicMock()
    embed.encode = MagicMock(return_value=np.random.rand(1, 384).astype("float32"))
    embed.encode_single = MagicMock(return_value=np.random.rand(384).astype("float32"))
    EmbeddingService._ready = True

    svc = NoteService(storage=storage)
    svc.embedding_service = embed

    from main import app
    app.dependency_overrides[get_note_service] = lambda: svc
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_get_note_md_returns_html_content(client):
    res = client.get("/api/notes/test-note-123")
    assert res.status_code == 200
    data = res.json()
    assert data["html_content"] is not None
    assert "<h1>" in data["html_content"]


def test_get_note_txt_has_null_html_content(client):
    storage = GuestStorage(session_id="test2")
    GuestStorage._sessions["test2"] = {"notes": {}, "embeddings": {}}
    txt_note = {**MOCK_NOTE, "id": "txt-note", "file_type": "txt",
                "embeddings": [np.random.rand(384).astype("float32")]}
    storage.add("txt-note", txt_note)
    embed = EmbeddingService()
    svc = NoteService(storage=storage)
    svc.embedding_service = embed

    from main import app
    app.dependency_overrides[get_note_service] = lambda: svc
    res = TestClient(app).get("/api/notes/txt-note")
    assert res.json()["html_content"] is None
    app.dependency_overrides.clear()


def test_update_title_returns_200(client):
    res = client.patch("/api/notes/test-note-123/title", json={"title": "New Title"})
    assert res.status_code == 200
    assert res.json()["title"] == "New Title"


def test_update_title_empty_returns_400(client):
    res = client.patch("/api/notes/test-note-123/title", json={"title": "   "})
    assert res.status_code == 400


def test_update_title_not_found_returns_404(client):
    res = client.patch("/api/notes/nonexistent/title", json={"title": "Title"})
    assert res.status_code == 404


def test_reprocess_note_returns_200(client):
    res = client.post("/api/notes/test-note-123/reprocess")
    assert res.status_code == 200


def test_reprocess_note_not_found_returns_404(client):
    res = client.post("/api/notes/nonexistent/reprocess")
    assert res.status_code == 404


def test_reprocess_all_returns_200(client):
    res = client.post("/api/notes/reprocess-all")
    assert res.status_code == 200
    assert "processed" in res.json()
    assert "total" in res.json()


def test_get_note_file_not_pdf_returns_400(client):
    res = client.get("/api/notes/test-note-123/file")
    assert res.status_code == 400


def test_get_note_file_not_found_returns_404(client):
    res = client.get("/api/notes/nonexistent/file")
    assert res.status_code == 404


def test_get_note_file_pdf_no_file_on_disk_returns_404(client):
    res = client.get("/api/notes/pdf-note-456/file")
    assert res.status_code == 404


def test_get_note_file_pdf_serves_file(client, tmp_data_dir):
    pdf_path = os.path.join(str(tmp_data_dir), "data", "uploads", "pdf-note-456.pdf")
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    with open(pdf_path, 'wb') as f:
        f.write(b"%PDF-1.4 fake pdf content")

    storage = GuestStorage(session_id="pdf-test")
    GuestStorage._sessions["pdf-test"] = {"notes": {}, "embeddings": {}}
    note_with_path = {**PDF_NOTE, "file_path": pdf_path,
                      "embeddings": [np.random.rand(384).astype("float32")]}
    storage.add("pdf-note-456", note_with_path)
    svc = NoteService(storage=storage)
    svc.embedding_service = EmbeddingService()

    from main import app
    app.dependency_overrides[get_note_service] = lambda: svc
    res = TestClient(app).get("/api/notes/pdf-note-456/file")
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"
    app.dependency_overrides.clear()


def test_upload_pdf_saves_file(client, tmp_data_dir):
    with patch("app.utils.file_processor.process_file", new=AsyncMock(return_value="pdf text")),          patch("app.api.notes.process_file", new=AsyncMock(return_value="pdf text")):
        pdf_bytes = b"%PDF-1.4 fake"
        res = client.post("/api/notes/upload",
                          files={"files": ("doc.pdf", io.BytesIO(pdf_bytes), "application/pdf")})
        assert res.status_code == 200
        note = res.json()[0]
        assert note["file_type"] == "pdf"


def test_keyword_search_with_tags_returns_filtered(client):
    res = client.get("/api/notes/search/keyword/test?tags=test")
    assert res.status_code == 200
    assert isinstance(res.json(), list)


def test_semantic_search_with_tags(client):
    res = client.get("/api/notes/search/semantic/content?tags=test")
    assert res.status_code == 200
    assert "results" in res.json()


def test_delete_note_with_pdf_file_removes_file(client, tmp_data_dir):
    pdf_path = os.path.join(str(tmp_data_dir), "data", "uploads", "del-note.pdf")
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    with open(pdf_path, 'wb') as f:
        f.write(b"%PDF fake")

    storage = GuestStorage(session_id="del-test")
    GuestStorage._sessions["del-test"] = {"notes": {}, "embeddings": {}}
    note = {**PDF_NOTE, "id": "del-note", "file_path": pdf_path,
            "embeddings": [np.random.rand(384).astype("float32")]}
    storage.add("del-note", note)
    svc = NoteService(storage=storage)
    svc.embedding_service = EmbeddingService()

    from main import app
    app.dependency_overrides[get_note_service] = lambda: svc
    res = TestClient(app).delete("/api/notes/del-note")
    assert res.status_code == 200
    assert not os.path.exists(pdf_path)
    app.dependency_overrides.clear()