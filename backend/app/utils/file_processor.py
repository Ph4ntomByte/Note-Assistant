import fitz
import re
import markdown


def clean_pdf_text(text: str) -> str:
    text = re.sub(r'\.{3,}[\s\d]*', '', text)
    text = re.sub(r'-{3,}', '', text)
    text = re.sub(r'_{3,}', '', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    lines = [l for l in text.split('\n') if len(l.strip()) > 2]
    return '\n'.join(lines).strip()


async def process_pdf(file_content: bytes) -> str:
    doc = fitz.open(stream=file_content, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text("text") + "\n\n"
    doc.close()
    return clean_pdf_text(text)


async def process_txt(file_content: bytes) -> str:
    return file_content.decode('utf-8')


async def process_md(file_content: bytes) -> str:
    return file_content.decode('utf-8')


async def convert_md_to_html(md_content: str) -> str:
    return markdown.markdown(md_content, extensions=['fenced_code', 'tables', 'nl2br'])


async def process_file(file_content: bytes, file_type: str) -> str:
    processors = {
        'pdf': process_pdf,
        'txt': process_txt,
        'md': process_md,
    }
    processor = processors.get(file_type)
    if not processor:
        raise ValueError(f"Unsupported file type: {file_type}")
    return await processor(file_content)