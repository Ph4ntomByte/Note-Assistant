from fastapi import APIRouter, File, UploadFile, HTTPException, Query, Form
from app.utils.file_processor import process_file, convert_md_to_html
from app.services.note_service import NoteService
from pydantic import BaseModel
from typing import List, Optional
import uuid
from datetime import datetime

router = APIRouter(prefix="/notes", tags=["notes"])


class TagsUpdateRequest(BaseModel):
    tags: List[str]


@router.post("/upload")
async def upload_notes(
    files: List[UploadFile] = File(...),
    tags: Optional[str] = Form(default=None)   
):
    import json
    note_service = NoteService()
    uploaded_notes = []

    parsed_tags: List[str] = []
    if tags:
        try:
            parsed_tags = json.loads(tags)
        except Exception:
            parsed_tags = []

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
            "upload_date": datetime.utcnow().isoformat(),
            "tags": parsed_tags
        }
        
        note = await note_service.create_note_with_embeddings(note_data)
        uploaded_notes.append(note)
    
    return uploaded_notes


@router.get("/")
async def get_all_notes():
    note_service = NoteService()
    return await note_service.get_all_notes()


@router.patch("/{note_id}/tags")
async def update_tags(note_id: str, body: TagsUpdateRequest):
    note_service = NoteService()
    updated = await note_service.update_tags(note_id, body.tags)
    if not updated:
        raise HTTPException(status_code=404, detail="Note not found")
    return updated


@router.get("/search/keyword/{query}")
async def keyword_search(
    query: str,
    tags: Optional[List[str]] = Query(default=None)
):
    note_service = NoteService()
    notes = await note_service.keyword_search(query, tags=tags)
    return notes


@router.get("/search/semantic/{query}")
async def semantic_search(
    query: str,
    k: int = Query(default=5, ge=1, le=20),
    tags: Optional[List[str]] = Query(default=None)
):
    note_service = NoteService()
    results = await note_service.semantic_search(query, k=k, tags=tags)
    return {
        "results": results,
        "query": query,
        "total_results": len(results)
    }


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
        "file_type": note['file_type'],
        "tags": note.get('tags', [])
    }

@router.delete("/{note_id}")
async def delete_note(note_id: str):
    note_service = NoteService()
    deleted = await note_service.delete_note(note_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Note not found")
    return {"message": "Note deleted successfully"}