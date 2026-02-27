import PyPDF2
from io import BytesIO
import markdown

async def process_pdf(file_content: bytes) -> str:
    pdf_file = BytesIO(file_content)
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n\n"
    
    return text.strip()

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