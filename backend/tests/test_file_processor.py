import pytest
from unittest.mock import patch, MagicMock
from app.utils.file_processor import process_file, process_pdf, clean_pdf_text


def test_process_pdf_returns_string():
    mock_doc = MagicMock()
    mock_page = MagicMock()
    mock_page.get_text.return_value = "some extracted text"
    mock_doc.__iter__ = MagicMock(return_value=iter([mock_page]))
    mock_doc.__enter__ = MagicMock(return_value=mock_doc)
    mock_doc.__exit__ = MagicMock(return_value=False)

    with patch("app.utils.file_processor.fitz.open", return_value=mock_doc):
        import asyncio
        result = asyncio.get_event_loop().run_until_complete(process_pdf(b"fake pdf bytes"))
        assert isinstance(result, str)


def test_process_file_pdf_calls_process_pdf():
    with patch("app.utils.file_processor.process_pdf") as mock_pdf:
        mock_pdf.return_value = "pdf text"
        import asyncio
        asyncio.get_event_loop().run_until_complete(process_file(b"data", "pdf"))
        mock_pdf.assert_called_once()


def test_clean_pdf_text_removes_dot_sequences():
    text = "Table of Contents...........Page 5\nActual content here"
    result = clean_pdf_text(text)
    assert "..........." not in result
    assert "Actual content here" in result


def test_clean_pdf_text_removes_short_lines():
    text = "A\nB\nThis is a proper line with enough content\nC"
    result = clean_pdf_text(text)
    assert "This is a proper line with enough content" in result


def test_clean_pdf_text_strips_whitespace():
    text = "  leading and trailing   \n  another line  "
    result = clean_pdf_text(text)
    assert not result.startswith(" ")


async def test_process_file_unsupported_raises():
    with pytest.raises(ValueError):
        await process_file(b"data", "xyz")