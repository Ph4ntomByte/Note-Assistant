import pytest
from app.services.chunking_service import ChunkingService


@pytest.fixture(autouse=True)
def service():
    return ChunkingService()


def test_empty_string_returns_empty_list():
    result = ChunkingService.chunk_text("")
    assert result == []


def test_none_like_whitespace_only_returns_empty():
    result = ChunkingService.chunk_text("   ")
    assert result == [] or all(c.strip() == "" for c in result)


def test_short_text_returns_single_chunk():
    text = "Hello world"
    result = ChunkingService.chunk_text(text)
    assert len(result) == 1
    assert result[0] == text


def test_text_exactly_chunk_size_returns_single_chunk():
    text = "a" * 500
    result = ChunkingService.chunk_text(text, chunk_size=500, overlap=50)
    assert len(result) == 1


def test_long_text_splits_into_multiple_chunks():
    text = "a" * 1200
    result = ChunkingService.chunk_text(text, chunk_size=500, overlap=50)
    assert len(result) > 1


def test_chunks_have_correct_max_length():
    text = "word " * 300
    result = ChunkingService.chunk_text(text, chunk_size=500, overlap=50)
    for chunk in result:
        assert len(chunk) <= 500


def test_overlap_content_appears_in_consecutive_chunks():
    text = "a" * 600
    result = ChunkingService.chunk_text(text, chunk_size=500, overlap=50)
    assert len(result) >= 2
    end_of_first = result[0][-50:]
    start_of_second = result[1][:50]
    assert end_of_first == start_of_second


def test_no_overlap_produces_non_overlapping_chunks():
    text = "a" * 1000
    result = ChunkingService.chunk_text(text, chunk_size=500, overlap=0)
    assert len(result) == 2


def test_text_with_no_spaces():
    text = "x" * 1500
    result = ChunkingService.chunk_text(text, chunk_size=500, overlap=50)
    assert len(result) > 1
    assert all(isinstance(c, str) for c in result)


def test_all_chunks_are_strings():
    text = "Some text to chunk into pieces. " * 50
    result = ChunkingService.chunk_text(text)
    assert all(isinstance(c, str) for c in result)


def test_content_fully_covered():
    text = "abcdefghij" * 200
    result = ChunkingService.chunk_text(text, chunk_size=100, overlap=10)
    combined = result[0]
    for i in range(1, len(result)):
        combined += result[i][10:]
    assert text[:len(combined)] == combined[:len(text)]