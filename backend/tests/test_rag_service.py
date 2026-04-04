import pytest
import numpy as np
from unittest.mock import MagicMock, AsyncMock
from app.services.rag_service import RAGService
from app.services.guest_storage import GuestStorage
from app.services.llm_service import LLMService
from app.services.embedding_service import EmbeddingService

MOCK_NOTE = {
    "id": "note-abc",
    "title": "Lecture Notes",
    "content": "Gradient descent is an optimization algorithm used in ML.",
    "file_type": "txt",
    "chunks": ["Gradient descent is an optimization algorithm used in ML."],
    "embeddings": [np.random.rand(384).astype("float32")],
    "tags": []
}


@pytest.fixture
def rag(tmp_data_dir):
    EmbeddingService._instance = None
    EmbeddingService._model = None
    EmbeddingService._ready = False
    LLMService._instance = None
    GuestStorage._sessions = {}

    storage = GuestStorage(session_id="test")
    storage.add("note-abc", MOCK_NOTE)

    embed = EmbeddingService()
    embed._model = MagicMock()
    embed.encode_single = MagicMock(return_value=np.random.rand(384).astype("float32"))
    EmbeddingService._ready = True

    llm = LLMService()
    llm.answer_question = AsyncMock(return_value="Generated answer.")
    llm.summarize_note = AsyncMock(return_value="Note summary.")
    llm.summarize_multiple_notes = AsyncMock(return_value="Multi note summary.")

    svc = RAGService(storage)
    svc.embedding_service = embed
    svc.llm_service = llm
    return svc


async def test_get_note_summary_returns_string(rag):
    assert isinstance(await rag.get_note_summary("note-abc"), str)


async def test_get_note_summary_calls_llm(rag):
    await rag.get_note_summary("note-abc")
    rag.llm_service.summarize_note.assert_called_once()


async def test_get_note_summary_passes_correct_title(rag):
    await rag.get_note_summary("note-abc")
    assert rag.llm_service.summarize_note.call_args[0][0] == "Lecture Notes"


async def test_get_note_summary_not_found_raises(rag):
    with pytest.raises(ValueError):
        await rag.get_note_summary("nonexistent-id")


async def test_get_multi_note_summary_returns_string(rag):
    assert isinstance(await rag.get_multi_note_summary(["note-abc"]), str)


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


async def test_answer_question_returns_dict(rag):
    result = await rag.answer_question("What is gradient descent?")
    assert isinstance(result, dict)
    assert "answer" in result
    assert "sources" in result
    assert "confidence" in result


async def test_answer_question_no_match_returns_fallback(rag):
    # Override semantic_search to return empty
    rag.notes_storage.semantic_search = MagicMock(return_value=[])
    result = await rag.answer_question("unrelated")
    assert result["confidence"] == 0.0
    assert result["sources"] == []