import pytest
from app.services.llm_service import LLMService


@pytest.fixture(autouse=True)
def llm():
    LLMService._instance = None
    svc = LLMService()
    yield svc
    LLMService._instance = None

async def test_answer_question_returns_string(llm):
    chunks = [{"title": "Lecture", "content": "gradient descent minimizes loss", "file_type": "txt"}]
    result = await llm.answer_question("What is gradient descent?", chunks)
    assert isinstance(result, str)


async def test_answer_question_no_chunks_returns_fallback(llm):
    result = await llm.answer_question("anything", [])
    assert isinstance(result, str)
    assert len(result) > 0


async def test_answer_question_includes_title(llm):
    chunks = [{"title": "MyNote", "content": "some content here", "file_type": "md"}]
    result = await llm.answer_question("question", chunks)
    assert "MyNote" in result


async def test_answer_question_uses_up_to_three_chunks(llm):
    chunks = [
        {"title": f"Note{i}", "content": f"content {i}", "file_type": "txt"}
        for i in range(5)
    ]
    result = await llm.answer_question("question", chunks)
    assert "Note0" in result
    assert "Note1" in result
    assert "Note2" in result
    assert "Note4" not in result


async def test_answer_question_single_chunk(llm):
    chunks = [{"title": "Solo", "content": "only chunk", "file_type": "txt"}]
    result = await llm.answer_question("question", chunks)
    assert "Solo" in result


# ── summarize_note ────────────────────────────────────────────────────────────

async def test_summarize_note_returns_string(llm):
    result = await llm.summarize_note("My Note", "Some content here\nSecond line\nThird line", "txt")
    assert isinstance(result, str)


async def test_summarize_note_includes_title(llm):
    result = await llm.summarize_note("My Note", "content", "txt")
    assert "My Note" in result


async def test_summarize_note_includes_file_type(llm):
    result = await llm.summarize_note("Note", "content", "pdf")
    assert "PDF" in result


async def test_summarize_note_long_content(llm):
    content = "\n".join([f"Line {i} with some text here" for i in range(20)])
    result = await llm.summarize_note("Long Note", content, "md")
    assert isinstance(result, str)
    assert len(result) > 0


async def test_summarize_note_short_content(llm):
    result = await llm.summarize_note("Short", "just one line", "txt")
    assert isinstance(result, str)
    assert len(result) > 0


async def test_summarize_note_includes_length(llm):
    content = "hello world"
    result = await llm.summarize_note("Note", content, "txt")
    assert str(len(content)) in result


async def test_summarize_multiple_returns_string(llm):
    notes = [{"title": "Note1", "content": "content one", "file_type": "txt"}]
    result = await llm.summarize_multiple_notes(notes)
    assert isinstance(result, str)


async def test_summarize_multiple_includes_all_titles(llm):
    notes = [
        {"title": "Alpha", "content": "content alpha", "file_type": "txt"},
        {"title": "Beta", "content": "content beta", "file_type": "md"},
    ]
    result = await llm.summarize_multiple_notes(notes)
    assert "Alpha" in result
    assert "Beta" in result


async def test_summarize_multiple_shows_count(llm):
    notes = [
        {"title": f"Note{i}", "content": f"content {i}", "file_type": "txt"}
        for i in range(3)
    ]
    result = await llm.summarize_multiple_notes(notes)
    assert "3" in result


async def test_summarize_multiple_single_note(llm):
    notes = [{"title": "Only", "content": "just this", "file_type": "pdf"}]
    result = await llm.summarize_multiple_notes(notes)
    assert "Only" in result