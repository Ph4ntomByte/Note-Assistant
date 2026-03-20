import pytest
from unittest.mock import MagicMock, AsyncMock
from app.services.rag_service import RAGService
from app.services.notes_storage import NotesStorage
from app.services.llm_service import LLMService
from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore


MOCK_NOTE = {
    "id": "note-abc",
    "title": "Lecture Notes",
    "content": "Gradient descent is an optimization algorithm used in ML.",
    "file_type": "txt",
    "chunks": ["Gradient descent is an optimization algorithm used in ML."],
    "tags": []
}


@pytest.fixture
def rag(tmp_data_dir):
    import numpy as np

    VectorStore._instance = None
    VectorStore._vectors = None
    VectorStore._id_map = None
    EmbeddingService._instance = None
    EmbeddingService._model = None
    EmbeddingService._ready = False
    LLMService._instance = None
    NotesStorage._instance = None
    NotesStorage._notes = None

    storage = NotesStorage()
    storage._notes = {"note-abc": MOCK_NOTE}

    store = VectorStore()
    store.save_index = MagicMock()
    store.search = MagicMock(return_value=[("note-abc_chunk_0", 0.88)])

    embed = EmbeddingService()
    embed._model = MagicMock()
    embed.encode_single = MagicMock(return_value=np.random.rand(384).astype("float32"))
    EmbeddingService._ready = True

    llm = LLMService()
    llm.answer_question = AsyncMock(return_value="Generated answer.")
    llm.summarize_note = AsyncMock(return_value="Note summary.")
    llm.summarize_multiple_notes = AsyncMock(return_value="Multi note summary.")

    svc = RAGService(storage)
    svc.vector_store = store
    svc.embedding_service = embed
    svc.llm_service = llm
    return svc



async def test_get_note_summary_returns_string(rag):
    result = await rag.get_note_summary("note-abc")
    assert isinstance(result, str)


async def test_get_note_summary_calls_llm(rag):
    await rag.get_note_summary("note-abc")
    rag.llm_service.summarize_note.assert_called_once()


async def test_get_note_summary_passes_correct_title(rag):
    await rag.get_note_summary("note-abc")
    args = rag.llm_service.summarize_note.call_args[0]
    assert args[0] == "Lecture Notes"


async def test_get_note_summary_not_found_raises(rag):
    with pytest.raises(ValueError):
        await rag.get_note_summary("nonexistent-id")


# ── get_multi_note_summary ────────────────────────────────────────────────────

async def test_get_multi_note_summary_returns_string(rag):
    result = await rag.get_multi_note_summary(["note-abc"])
    assert isinstance(result, str)


async def test_get_multi_note_summary_calls_llm(rag):
    await rag.get_multi_note_summary(["note-abc"])
    rag.llm_service.summarize_multiple_notes.assert_called_once()


async def test_get_multi_note_summary_no_notes_raises(rag):
    with pytest.raises(ValueError):
        await rag.get_multi_note_summary(["nonexistent"])


async def test_get_multi_note_summary_skips_missing(rag):
    result = await rag.get_multi_note_summary(["note-abc", "missing-id"])
    assert isinstance(result, str)
    rag.llm_service.summarize_multiple_notes.assert_called_once()
    notes_passed = rag.llm_service.summarize_multiple_notes.call_args[0][0]
    assert len(notes_passed) == 1