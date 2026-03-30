from fastapi import APIRouter, File, UploadFile, HTTPException, Query, Form, Depends
from fastapi.responses import FileResponse
from app.utils.file_processor import process_file, convert_md_to_html
from app.services.note_service import NoteService
from app.api.deps import get_note_service
from pydantic import BaseModel
from typing import List, Optional
import uuid
import os
from datetime import datetime

router = APIRouter(prefix="/notes", tags=["notes"])

UPLOADS_DIR = "data/uploads"
os.makedirs(UPLOADS_DIR, exist_ok=True)


class TagsUpdateRequest(BaseModel):
    tags: List[str]


class TitleUpdateRequest(BaseModel):
    title: str


@router.post("/upload")
async def upload_notes(
    files: List[UploadFile] = File(...),
    tags: Optional[str] = Form(default=None),
    note_service: NoteService = Depends(get_note_service)
):
    import json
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
        note_id = str(uuid.uuid4())

        file_path = None
        if file_type == 'pdf':
            file_path = os.path.join(UPLOADS_DIR, f"{note_id}.pdf")
            with open(file_path, 'wb') as f:
                f.write(file_content)

        note_data = {
            "id": note_id,
            "title": file.filename.rsplit('.', 1)[0],
            "content": content,
            "file_type": file_type,
            "size": len(file_content),
            "upload_date": datetime.utcnow().isoformat(),
            "tags": parsed_tags,
            "file_path": file_path
        }

        note = await note_service.create_note_with_embeddings(note_data)
        uploaded_notes.append(note)

    return uploaded_notes


@router.get("/")
async def get_all_notes(note_service: NoteService = Depends(get_note_service)):
    return await note_service.get_all_notes()


@router.post("/reprocess-all")
async def reprocess_all_notes(note_service: NoteService = Depends(get_note_service)):
    return await note_service.reprocess_all_notes()


@router.patch("/{note_id}/tags")
async def update_tags(
    note_id: str,
    body: TagsUpdateRequest,
    note_service: NoteService = Depends(get_note_service)
):
    updated = await note_service.update_tags(note_id, body.tags)
    if not updated:
        raise HTTPException(status_code=404, detail="Note not found")
    return updated


@router.patch("/{note_id}/title")
async def update_title(
    note_id: str,
    body: TitleUpdateRequest,
    note_service: NoteService = Depends(get_note_service)
):
    title = body.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="Title cannot be empty")
    updated = await note_service.update_title(note_id, title)
    if not updated:
        raise HTTPException(status_code=404, detail="Note not found")
    return updated


@router.post("/{note_id}/reprocess")
async def reprocess_note(
    note_id: str,
    note_service: NoteService = Depends(get_note_service)
):
    result = await note_service.reprocess_note(note_id)
    if not result:
        raise HTTPException(status_code=404, detail="Note not found")
    return result


@router.get("/search/keyword/{query}")
async def keyword_search(
    query: str,
    tags: Optional[List[str]] = Query(default=None),
    note_service: NoteService = Depends(get_note_service)
):
    return await note_service.keyword_search(query, tags=tags)


@router.get("/search/semantic/{query}")
async def semantic_search(
    query: str,
    k: int = Query(default=5, ge=1, le=20),
    tags: Optional[List[str]] = Query(default=None),
    note_service: NoteService = Depends(get_note_service)
):
    results = await note_service.semantic_search(query, k=k, tags=tags)
    return {"results": results, "query": query, "total_results": len(results)}


@router.get("/{note_id}/file")
async def get_note_file(
    note_id: str,
    note_service: NoteService = Depends(get_note_service)
):
    note = await note_service.get_note_by_id(note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    if note.get('file_type') != 'pdf':
        raise HTTPException(status_code=400, detail="File is not a PDF")

    file_path = note.get('file_path')
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="PDF file not found on disk")

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=f"{note['title']}.pdf",
        headers={"Content-Disposition": f"inline; filename=\"{note['title']}.pdf\""}
    )


@router.get("/{note_id}")
async def get_note(
    note_id: str,
    note_service: NoteService = Depends(get_note_service)
):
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
        "tags": note.get('tags', []),
        "file_path": note.get('file_path')
    }


@router.delete("/{note_id}")
async def delete_note(
    note_id: str,
    note_service: NoteService = Depends(get_note_service)
):
    note = await note_service.get_note_by_id(note_id)
    if note and note.get('file_path') and os.path.exists(note['file_path']):
        os.remove(note['file_path'])

    deleted = await note_service.delete_note(note_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Note not found")
    return {"message": "Note deleted successfully"}