from fastapi import APIRouter, File, UploadFile, HTTPException, Query
from app.utils.file_processor import process_file, convert_md_to_html
from app.services.note_service import NoteService
from typing import List
import uuid
from datetime import datetime

router = APIRouter(prefix="/notes", tags=["notes"])

@router.post("/upload")
async def upload_notes(files: List[UploadFile] = File(...)):
    note_service = NoteService()
    uploaded_notes = []
    
    for file in files:
        file_type = file.filename.split('.')[-1].lower()
        
        if file_type not in ['md', 'txt', 'pdf']:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {file_type}")
        
        file_content = await file.read()
        content = await process_file(file_content, file_type)
        
        note_data = {
            "id": str(uuid.uuid4()),
            "title": file.filename.rsplit('.', 1)[0],
            "content": content,
            "file_type": file_type,
            "size": len(file_content),
            "upload_date": datetime.utcnow().isoformat()
        }
        
        note = await note_service.create_note_with_embeddings(note_data)
        uploaded_notes.append(note)
    
    return uploaded_notes

@router.get("/")
async def get_all_notes():
    note_service = NoteService()
    notes = await note_service.get_all_notes()
    return notes

@router.get("/{note_id}")
async def get_note(note_id: str):
    note_service = NoteService()
    note = await note_service.get_note_by_id(note_id)
    
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    
    html_content = None
    if note['file_type'] == 'md':
        html_content = await convert_md_to_html(note['content'])
    
    return {
        "id": note['id'],
        "title": note['title'],
        "content": note['content'],
        "html_content": html_content,
        "file_type": note['file_type']
    }

@router.delete("/{note_id}")
async def delete_note(note_id: str):
    note_service = NoteService()
    deleted = await note_service.delete_note(note_id)
    
    if not deleted:
        raise HTTPException(status_code=404, detail="Note not found")
    
    return {"message": "Note deleted successfully"}

@router.get("/search/keyword/{query}")
async def keyword_search(query: str):
    note_service = NoteService()
    notes = await note_service.keyword_search(query)
    return notes

@router.get("/search/semantic/{query}")
async def semantic_search(
    query: str, 
    k: int = Query(default=5, ge=1, le=20)
):
    note_service = NoteService()
    results = await note_service.semantic_search(query, k=k)
    
    return {
        "results": results,
        "query": query,
        "total_results": len(results)
    }