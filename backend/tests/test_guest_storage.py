import pytest
import numpy as np
from app.services.guest_storage import GuestStorage


@pytest.fixture(autouse=True)
def reset():
    GuestStorage._sessions = {}
    yield
    GuestStorage._sessions = {}


@pytest.fixture
def storage():
    return GuestStorage(session_id="test")


def make_note(note_id="note-a", tags=None, content="some content"):
    emb = np.random.rand(384).astype("float32")
    return {
        "id": note_id,
        "title": f"Title {note_id}",
        "content": content,
        "file_type": "txt",
        "size": len(content),
        "upload_date": "2026-01-01T00:00:00",
        "tags": tags or [],
        "chunks": [content],
        "embeddings": [emb],
    }


def test_new_storage_is_empty(storage):
    assert storage.get_all() == []


def test_add_and_get(storage):
    storage.add("note-a", make_note("note-a"))
    result = storage.get("note-a")
    assert result is not None
    assert result["id"] == "note-a"


def test_get_nonexistent_returns_none(storage):
    assert storage.get("nonexistent") is None


def test_get_all_returns_all_notes(storage):
    storage.add("note-a", make_note("note-a"))
    storage.add("note-b", make_note("note-b"))
    assert len(storage.get_all()) == 2


def test_delete_removes_note(storage):
    storage.add("note-a", make_note("note-a"))
    assert storage.delete("note-a") is True
    assert storage.get("note-a") is None


def test_delete_nonexistent_returns_false(storage):
    assert storage.delete("nonexistent") is False


def test_delete_removes_embeddings(storage):
    storage.add("note-a", make_note("note-a"))
    storage.delete("note-a")
    assert len(storage._embeddings) == 0


def test_update_tags(storage):
    storage.add("note-a", make_note("note-a"))
    result = storage.update_tags("note-a", ["ml", "lecture"])
    assert result["tags"] == ["ml", "lecture"]


def test_update_tags_nonexistent_returns_none(storage):
    assert storage.update_tags("nonexistent", ["ml"]) is None


def test_update_title(storage):
    storage.add("note-a", make_note("note-a"))
    result = storage.update_title("note-a", "New Title")
    assert result["title"] == "New Title"


def test_update_title_nonexistent_returns_none(storage):
    assert storage.update_title("nonexistent", "Title") is None


def test_update_chunks_replaces_chunks(storage):
    storage.add("note-a", make_note("note-a"))
    new_embs = [np.random.rand(384).astype("float32"), np.random.rand(384).astype("float32")]
    result = storage.update_chunks("note-a", ["chunk 1", "chunk 2"], new_embs)
    assert result["chunks"] == ["chunk 1", "chunk 2"]
    assert len(storage._embeddings) == 2


def test_update_chunks_removes_old_embeddings(storage):
    storage.add("note-a", make_note("note-a"))
    assert len(storage._embeddings) == 1
    storage.update_chunks("note-a", ["new chunk"], [np.random.rand(384).astype("float32")])
    # old embedding gone, one new one
    assert len(storage._embeddings) == 1


def test_keyword_search_finds_by_title(storage):
    storage.add("note-a", make_note("note-a", content="gradient descent"))
    results = storage.search("gradient")
    assert len(results) == 1


def test_keyword_search_finds_by_content(storage):
    storage.add("note-a", make_note("note-a", content="backpropagation algorithm"))
    results = storage.search("backpropagation")
    assert len(results) == 1


def test_keyword_search_no_match_returns_empty(storage):
    storage.add("note-a", make_note("note-a"))
    results = storage.search("zzznomatch")
    assert results == []


def test_keyword_search_tag_filter(storage):
    storage.add("note-a", make_note("note-a", tags=["ml"]))
    storage.add("note-b", make_note("note-b", tags=["cv"]))
    results = storage.search("content", tags=["ml"])
    assert len(results) == 1
    assert results[0]["id"] == "note-a"


def test_semantic_search_empty_returns_empty(storage):
    query = np.random.rand(384).astype("float32")
    results = storage.semantic_search(query, k=5)
    assert results == []


def test_semantic_search_returns_results(storage):
    storage.add("note-a", make_note("note-a"))
    query = np.random.rand(384).astype("float32")
    results = storage.semantic_search(query, k=5)
    assert len(results) == 1
    assert results[0]["note_id"] == "note-a"


def test_semantic_search_result_has_expected_keys(storage):
    storage.add("note-a", make_note("note-a"))
    query = np.random.rand(384).astype("float32")
    result = storage.semantic_search(query, k=5)[0]
    assert "note_id" in result
    assert "title" in result
    assert "chunk_content" in result
    assert "similarity_score" in result


def test_semantic_search_score_is_float(storage):
    storage.add("note-a", make_note("note-a"))
    query = np.random.rand(384).astype("float32")
    result = storage.semantic_search(query, k=5)[0]
    assert isinstance(result["similarity_score"], float)


def test_semantic_search_tag_filter_excludes_non_matching(storage):
    storage.add("note-a", make_note("note-a", tags=["ml"]))
    query = np.random.rand(384).astype("float32")
    results = storage.semantic_search(query, k=5, tags=["cv"])
    assert results == []


def test_semantic_search_tag_filter_includes_matching(storage):
    storage.add("note-a", make_note("note-a", tags=["ml"]))
    query = np.random.rand(384).astype("float32")
    results = storage.semantic_search(query, k=5, tags=["ml"])
    assert len(results) == 1


def test_sessions_are_isolated():
    s1 = GuestStorage(session_id="user-1")
    s2 = GuestStorage(session_id="user-2")
    s1.add("note-a", make_note("note-a"))
    assert s2.get("note-a") is None
    assert len(s2.get_all()) == 0