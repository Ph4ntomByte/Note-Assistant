from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
from typing import List
from embeddings.index import SemanticIndex
import io
import PyPDF2

router = APIRouter()
semantic_index = SemanticIndex()

class Query(BaseModel):
    query: str
    top_k: int = 5

@router.post("/upload")
async def upload_notes(files: List[UploadFile] = File(...)):
    notes = []
    for file in files:
        content_bytes = await file.read()
        file_type = file.filename.split('.')[-1].lower()
        if file_type == 'pdf':
            reader = PyPDF2.PdfReader(io.BytesIO(content_bytes))
            text = "\n".join([p.extract_text() or "" for p in reader.pages])
        else:
            text = content_bytes.decode()
        note = {"filename": file.filename, "content": text, "fileType": file_type}
        notes.append(note)
        semantic_index.add_text(text, file.filename)
    return {"status": "indexed", "count": len(notes), "notes": notes}

@router.post("/search")
def search(query: Query):
    results = semantic_index.search(query.query, k=query.top_k)
    return {"results": results}
