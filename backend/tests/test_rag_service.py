import pytest
import numpy as np
from unittest.mock import MagicMock, AsyncMock


@pytest.fixture
def mock_embedding_service():
    svc = MagicMock()
    svc.encode_single = MagicMock(
        return_value=np.random.rand(384).astype(np.float32)
    )
    return svc


@pytest.fixture
def mock_vector_store():
    store = MagicMock()
    store.search = MagicMock(return_value=[
        ("note_abc_chunk_0", 0.91),
        ("note_abc_chunk_1", 0.78),
        ("note_xyz_chunk_0", 0.65),
    ])
    return store


@pytest.fixture
def mock_notes_storage():
    storage = MagicMock()
    storage.get = MagicMock(side_effect=lambda note_id: {
        "note_abc": {
            "id": "note_abc",
            "title": "Lecture Notes",
            "file_type": "md",
            "chunks": ["chunk zero content", "chunk one content"],
            "tags": ["ml"]
        },
        "note_xyz": {
            "id": "note_xyz",
            "title": "Project Plan",
            "file_type": "txt",
            "chunks": ["chunk zero of xyz"],
            "tags": []
        }
    }.get(note_id))
    return storage


@pytest.fixture
def mock_llm_service():
    svc = MagicMock()
    svc.answer_question = AsyncMock(return_value="This is the generated answer.")
    svc.summarize_note = AsyncMock(return_value="Summary of the note.")
    return svc


@pytest.fixture
def rag_service(mock_embedding_service, mock_vector_store, mock_notes_storage, mock_llm_service):
    from app.services.rag_service import RAGService
    svc = RAGService.__new__(RAGService)
    svc.embedding_service = mock_embedding_service
    svc.vector_store = mock_vector_store
    svc.notes_storage = mock_notes_storage   # matches self.notes_storage in rag_service.py
    svc.llm_service = mock_llm_service
    return svc


async def test_retrieve_returns_list(rag_service):
    results = await rag_service.retrieve_relevant_chunks("what is machine learning", k=3)
    assert isinstance(results, list)


async def test_retrieve_correct_count(rag_service):
    results = await rag_service.retrieve_relevant_chunks("test query", k=3)
    assert len(results) == 3


async def test_retrieve_result_has_required_fields(rag_service):
    results = await rag_service.retrieve_relevant_chunks("test query", k=3)
    for r in results:
        assert "note_id" in r
        assert "title" in r
        assert "content" in r       # real field name in rag_service.py
        assert "similarity" in r    # real field name in rag_service.py


async def test_retrieve_scores_are_floats(rag_service):
    results = await rag_service.retrieve_relevant_chunks("test query", k=3)
    for r in results:
        assert isinstance(r["similarity"], float)


async def test_retrieve_empty_store_returns_empty(rag_service, mock_vector_store):
    mock_vector_store.search.return_value = []
    results = await rag_service.retrieve_relevant_chunks("test query", k=5)
    assert results == []


async def test_retrieve_skips_missing_notes(rag_service):
    rag_service.notes_storage.get.side_effect = None
    rag_service.notes_storage.get.return_value = None
    results = await rag_service.retrieve_relevant_chunks("test query", k=3)
    assert results == []


async def test_retrieve_skips_out_of_range_chunk(rag_service, mock_vector_store):
    mock_vector_store.search.return_value = [("note_abc_chunk_99", 0.9)]
    results = await rag_service.retrieve_relevant_chunks("test query", k=1)
    assert results == []


async def test_answer_question_returns_answer_string(rag_service):
    result = await rag_service.answer_question("What is gradient descent?", k=3)
    assert "answer" in result
    assert isinstance(result["answer"], str)


async def test_answer_question_returns_sources(rag_service):
    result = await rag_service.answer_question("What is gradient descent?", k=3)
    assert "sources" in result
    assert isinstance(result["sources"], list)


async def test_answer_question_returns_confidence(rag_service):
    result = await rag_service.answer_question("test", k=3)
    assert "confidence" in result
    assert isinstance(result["confidence"], float)


async def test_answer_question_confidence_range(rag_service):
    result = await rag_service.answer_question("test", k=3)
    assert 0.0 <= result["confidence"] <= 1.0


async def test_answer_question_no_chunks_returns_fallback(rag_service, mock_vector_store):
    mock_vector_store.search.return_value = []
    result = await rag_service.answer_question("unanswerable question", k=3)
    assert "answer" in result
    assert result["answer"] is not None
    assert result["confidence"] == 0.0
    assert result["sources"] == []


async def test_embedding_service_called_with_query(rag_service):
    await rag_service.retrieve_relevant_chunks("my query", k=3)
    rag_service.embedding_service.encode_single.assert_called_once_with("my query")


async def test_vector_store_called_with_correct_k(rag_service):
    await rag_service.retrieve_relevant_chunks("my query", k=7)
    args, kwargs = rag_service.vector_store.search.call_args
    assert kwargs.get("k", args[1] if len(args) > 1 else None) == 7


async def test_sources_deduplicates_notes(rag_service):
    result = await rag_service.answer_question("test", k=3)
    note_ids = [s["note_id"] for s in result["sources"]]
    assert len(note_ids) == len(set(note_ids))


async def test_chunks_used_count_in_response(rag_service):
    result = await rag_service.answer_question("test", k=3)
    assert "chunks_used" in result
    assert result["chunks_used"] == 3