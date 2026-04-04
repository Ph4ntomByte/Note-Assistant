import pytest
import numpy as np
from unittest.mock import MagicMock, patch, call
from datetime import datetime
from app.services.notes_storage import NotesStorage, _note_to_dict
from app.models import Note, Chunk


def make_note_orm(note_id="n1", user_id="u1", title="T", content="C",
                  file_type="txt", size=10, tags=None, file_path=None, chunks=None):
    note = MagicMock(spec=Note)
    note.id = note_id
    note.user_id = user_id
    note.title = title
    note.content = content
    note.file_type = file_type
    note.size = size
    note.upload_date = datetime(2026, 1, 1)
    note.tags = tags or []
    note.file_path = file_path
    note.chunks = chunks or []
    return note


@pytest.fixture
def db():
    return MagicMock()


@pytest.fixture
def storage(db):
    return NotesStorage(user_id="u1", db=db)


# ── _note_to_dict ─────────────────────────────────────────────────────────────

def test_note_to_dict_basic():
    chunk = MagicMock()
    chunk.content = "chunk text"
    note = make_note_orm(chunks=[chunk])
    d = _note_to_dict(note)
    assert d["id"] == "n1"
    assert d["chunks"] == ["chunk text"]
    assert d["upload_date"] == "2026-01-01T00:00:00"


def test_note_to_dict_no_upload_date():
    note = make_note_orm()
    note.upload_date = None
    d = _note_to_dict(note)
    assert d["upload_date"] is None


def test_note_to_dict_tags_none_becomes_empty_list():
    note = make_note_orm()
    note.tags = None
    d = _note_to_dict(note)
    assert d["tags"] == []


# ── add ───────────────────────────────────────────────────────────────────────

def test_add_creates_note_and_commits(storage, db):
    note_data = {
        "title": "T", "content": "C", "file_type": "txt",
        "size": 10, "tags": ["ml"], "file_path": None,
        "chunks": ["chunk1"], "embeddings": [np.random.rand(384).astype("float32")]
    }
    db.refresh = MagicMock()
    storage.add("n1", note_data)
    db.add.assert_called()
    db.commit.assert_called_once()


def test_add_without_embeddings(storage, db):
    note_data = {
        "title": "T", "content": "C", "file_type": "txt",
        "size": 10, "chunks": ["c1"]
    }
    db.refresh = MagicMock()
    storage.add("n1", note_data)
    db.commit.assert_called_once()


# ── get ───────────────────────────────────────────────────────────────────────

def test_get_returns_dict_when_found(storage, db):
    note = make_note_orm()
    db.query.return_value.filter.return_value.first.return_value = note
    result = storage.get("n1")
    assert result["id"] == "n1"


def test_get_returns_none_when_not_found(storage, db):
    db.query.return_value.filter.return_value.first.return_value = None
    assert storage.get("missing") is None


# ── get_all ───────────────────────────────────────────────────────────────────

def test_get_all_returns_list(storage, db):
    notes = [make_note_orm("n1"), make_note_orm("n2")]
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = notes
    result = storage.get_all()
    assert len(result) == 2
    assert result[0]["id"] == "n1"


def test_get_all_empty(storage, db):
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = []
    assert storage.get_all() == []


# ── delete ────────────────────────────────────────────────────────────────────

def test_delete_returns_true_when_found(storage, db):
    note = make_note_orm()
    db.query.return_value.filter.return_value.first.return_value = note
    assert storage.delete("n1") is True
    db.delete.assert_called_once_with(note)
    db.commit.assert_called_once()


def test_delete_returns_false_when_not_found(storage, db):
    db.query.return_value.filter.return_value.first.return_value = None
    assert storage.delete("missing") is False
    db.commit.assert_not_called()


# ── update_tags ───────────────────────────────────────────────────────────────

def test_update_tags_sets_tags(storage, db):
    note = make_note_orm()
    db.query.return_value.filter.return_value.first.return_value = note
    db.refresh = MagicMock()
    result = storage.update_tags("n1", ["ml", "ai"])
    assert note.tags == ["ml", "ai"]
    db.commit.assert_called_once()


def test_update_tags_returns_none_when_not_found(storage, db):
    db.query.return_value.filter.return_value.first.return_value = None
    assert storage.update_tags("missing", ["ml"]) is None


# ── update_title ──────────────────────────────────────────────────────────────

def test_update_title_sets_title(storage, db):
    note = make_note_orm()
    db.query.return_value.filter.return_value.first.return_value = note
    db.refresh = MagicMock()
    storage.update_title("n1", "New Title")
    assert note.title == "New Title"
    db.commit.assert_called_once()


def test_update_title_returns_none_when_not_found(storage, db):
    db.query.return_value.filter.return_value.first.return_value = None
    assert storage.update_title("missing", "T") is None


# ── update_chunks ─────────────────────────────────────────────────────────────

def test_update_chunks_deletes_and_reinserts(storage, db):
    note = make_note_orm()
    db.query.return_value.filter.return_value.first.return_value = note
    db.query.return_value.filter.return_value.delete = MagicMock()
    db.refresh = MagicMock()
    embs = [np.random.rand(384).astype("float32")]
    storage.update_chunks("n1", ["new chunk"], embs)
    db.commit.assert_called_once()
    db.add.assert_called()


def test_update_chunks_returns_none_when_not_found(storage, db):
    db.query.return_value.filter.return_value.first.return_value = None
    assert storage.update_chunks("missing", ["c"]) is None


# ── search ────────────────────────────────────────────────────────────────────

def test_search_finds_by_content(storage, db):
    note = make_note_orm(content="gradient descent algorithm")
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [note]
    results = storage.search("gradient")
    assert len(results) == 1


def test_search_no_match_returns_empty(storage, db):
    note = make_note_orm(content="something else")
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [note]
    results = storage.search("zzznomatch")
    assert results == []


def test_search_filters_by_tags(storage, db):
    note_ml = make_note_orm("n1", content="ml content", tags=["ml"])
    note_cv = make_note_orm("n2", content="cv content", tags=["cv"])
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [note_ml, note_cv]
    results = storage.search("content", tags=["ml"])
    assert len(results) == 1
    assert results[0]["id"] == "n1"


def test_search_by_title(storage, db):
    note = make_note_orm(title="Lecture on ML", content="irrelevant")
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [note]
    results = storage.search("lecture")
    assert len(results) == 1


def test_search_by_tag_text(storage, db):
    note = make_note_orm(content="other", tags=["machinelearning"])
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [note]
    results = storage.search("machinelearning")
    assert len(results) == 1