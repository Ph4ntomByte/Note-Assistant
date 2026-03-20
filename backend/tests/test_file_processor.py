import pytest
from app.utils.file_processor import process_file, process_pdf, process_txt, process_md, convert_md_to_html



async def test_process_txt_returns_string():
    result = await process_txt(b"hello world")
    assert result == "hello world"


async def test_process_txt_multiline():
    result = await process_txt(b"line one\nline two\nline three")
    assert "line one" in result
    assert "line three" in result


async def test_process_txt_empty():
    result = await process_txt(b"")
    assert result == ""



async def test_process_md_returns_string():
    result = await process_md(b"# Heading\nsome content")
    assert isinstance(result, str)


async def test_process_md_preserves_content():
    result = await process_md(b"# Title\nparagraph text")
    assert "Title" in result
    assert "paragraph text" in result


async def test_process_md_empty():
    result = await process_md(b"")
    assert result == ""



async def test_process_file_txt():
    result = await process_file(b"plain text content", "txt")
    assert result == "plain text content"


async def test_process_file_md():
    result = await process_file(b"# heading", "md")
    assert "heading" in result


async def test_process_file_unsupported_raises():
    with pytest.raises(ValueError):
        await process_file(b"data", "docx")



async def test_convert_md_to_html_returns_html():
    result = await convert_md_to_html("# Title")
    assert "<h1>" in result


async def test_convert_md_to_html_code_block():
    result = await convert_md_to_html("```python\nprint('hello')\n```")
    assert "code" in result


async def test_convert_md_to_html_table():
    md = "| a | b |\n|---|---|\n| 1 | 2 |"
    result = await convert_md_to_html(md)
    assert "<table>" in result