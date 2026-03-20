import pytest
import numpy as np
from unittest.mock import MagicMock
from app.services.note_service import NoteService
from app.services.notes_storage import NotesStorage
from app.services.vector_store import VectorStore
from app.services.embedding_service import EmbeddingService


MOCK_NOTE = {
    "id": "note-123",
    "title": "Test Note",
    "content": "This is test content for the note service.",
    "file_type": "txt",
    "size": 42,
    "upload_date": "2026-01-01T00:00:00",
    "tags": ["test"],
    "chunks": ["This is test content for the note service."]
}


@pytest.fixture
def service(tmp_data_dir):
    VectorStore._instance = None
    VectorStore._vectors = None
    VectorStore._id_map = None
    EmbeddingService._instance = None
    EmbeddingService._model = None
    EmbeddingService._ready = False
    NotesStorage._instance = None
    NotesStorage._notes = None

    storage = NotesStorage()
    storage._notes = {"note-123": {**MOCK_NOTE}}

    store = VectorStore()
    store.save_index = MagicMock()
    store.add_vectors = MagicMock()
    store.remove_vectors_by_note_id = MagicMock()
    store.search = MagicMock(return_value=[("note-123_chunk_0", 0.85)])

    embed = EmbeddingService()
    embed._model = MagicMock()
    embed.encode = MagicMock(return_value=np.random.rand(1, 384).astype("float32"))
    embed.encode_single = MagicMock(return_value=np.random.rand(384).astype("float32"))
    EmbeddingService._ready = True

    svc = NoteService()
    svc.storage = storage
    svc.vector_store = store
    svc.embedding_service = embed
    return svc



async def test_create_note_stores_note(service):
    note_data = {
        "id": "new-note",
        "title": "New Note",
        "content": "Some content here for testing purposes.",
        "file_type": "txt",
        "size": 38,
        "upload_date": "2026-01-01T00:00:00",
        "tags": []
    }
    result = await service.create_note_with_embeddings(note_data)
    assert result["id"] == "new-note"


async def test_create_note_adds_chunks(service):
    note_data = {
        "id": "new-note-2",
        "title": "Note",
        "content": "Content that will be chunked.",
        "file_type": "txt",
        "size": 28,
        "upload_date": "2026-01-01T00:00:00",
        "tags": []
    }
    result = await service.create_note_with_embeddings(note_data)
    assert "chunks" in result


async def test_create_note_calls_add_vectors(service):
    note_data = {
        "id": "new-note-3",
        "title": "Note",
        "content": "Some content to embed.",
        "file_type": "txt",
        "size": 22,
        "upload_date": "2026-01-01T00:00:00",
        "tags": []
    }
    await service.create_note_with_embeddings(note_data)
    service.vector_store.add_vectors.assert_called_once()


async def test_create_note_default_tags(service):
    note_data = {
        "id": "new-note-4",
        "title": "Note",
        "content": "content",
        "file_type": "txt",
        "size": 7,
        "upload_date": "2026-01-01T00:00:00",
    }
    result = await service.create_note_with_embeddings(note_data)
    assert result["tags"] == []



async def test_update_tags_sanitizes_whitespace(service):
    result = await service.update_tags("note-123", ["  ML  ", " lecture "])
    assert "ml" in result["tags"]
    assert "lecture" in result["tags"]


async def test_update_tags_removes_duplicates(service):
    result = await service.update_tags("note-123", ["ml", "ml", "ML"])
    assert result["tags"].count("ml") == 1


async def test_update_tags_removes_empty(service):
    result = await service.update_tags("note-123", ["ml", "", "  "])
    assert "" not in result["tags"]


async def test_update_tags_not_found_returns_none(service):
    result = await service.update_tags("nonexistent", ["ml"])
    assert result is None



async def test_semantic_search_with_tag_filter(service):
    results = await service.semantic_search("test", k=5, tags=["test"])
    assert isinstance(results, list)


async def test_semantic_search_tag_filter_excludes_non_matching(service):
    results = await service.semantic_search("test", k=5, tags=["nonexistent-tag"])
    assert results == []



async def test_keyword_search_with_tags(service):
    results = await service.keyword_search("test", tags=["test"])
    assert isinstance(results, list)


async def test_keyword_search_no_tags(service):
    results = await service.keyword_search("test")
    assert isinstance(results, list)