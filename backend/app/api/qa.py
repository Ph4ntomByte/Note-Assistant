from fastapi import APIRouter, HTTPException, Depends
from app.services.rag_service import RAGService
from app.services.note_service import NoteService
from app.api.deps import get_note_service
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/qa", tags=["question-answering"])


class QuestionRequest(BaseModel):
    question: str
    k: int = 5


class SummaryRequest(BaseModel):
    note_ids: List[str]


@router.post("/ask")
async def ask_question(
    request: QuestionRequest,
    note_service: NoteService = Depends(get_note_service)
):
    rag_service = RAGService(note_service.storage)
    rag_service.vector_store = note_service.vector_store
    try:
        return await rag_service.answer_question(request.question, request.k)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/summarize/{note_id}")
async def summarize_note(
    note_id: str,
    note_service: NoteService = Depends(get_note_service)
):
    rag_service = RAGService(note_service.storage)
    try:
        summary = await rag_service.get_note_summary(note_id)
        return {"summary": summary, "note_id": note_id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/summarize-multiple")
async def summarize_multiple_notes(
    request: SummaryRequest,
    note_service: NoteService = Depends(get_note_service)
):
    rag_service = RAGService(note_service.storage)
    try:
        summary = await rag_service.get_multi_note_summary(request.note_ids)
        return {"summary": summary, "notes_count": len(request.note_ids)}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))