from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from typing import List, Dict


class RAGService:

    def __init__(self, notes_storage):
        self.embedding_service = EmbeddingService()
        self.llm_service = LLMService()
        self.notes_storage = notes_storage

    async def answer_question(self, question: str, k: int = 5) -> Dict:
        query_embedding = self.embedding_service.encode_single(question)
        relevant_chunks = self.notes_storage.semantic_search(query_embedding, k=k)

        if not relevant_chunks:
            return {
                "answer": "I couldn't find any relevant information in your notes to answer this question.",
                "sources": [],
                "confidence": 0.0,
                "chunks_used": 0
            }

        llm_chunks = [
            {"title": c["title"], "content": c["chunk_content"], "file_type": c["file_type"]}
            for c in relevant_chunks
        ]
        answer = await self.llm_service.answer_question(question, llm_chunks)

        seen = set()
        sources = []
        for chunk in relevant_chunks:
            if chunk["note_id"] not in seen:
                sources.append({
                    "note_id": chunk["note_id"],
                    "title": chunk["title"],
                    "file_type": chunk["file_type"],
                    "similarity": chunk["similarity_score"]
                })
                seen.add(chunk["note_id"])

        avg_similarity = sum(c["similarity_score"] for c in relevant_chunks) / len(relevant_chunks)

        return {
            "answer": answer,
            "sources": sources,
            "confidence": avg_similarity,
            "chunks_used": len(relevant_chunks)
        }

    async def get_note_summary(self, note_id: str) -> str:
        note = self.notes_storage.get(note_id)
        if not note:
            raise ValueError("Note not found")
        return await self.llm_service.summarize_note(
            note['title'], note['content'], note['file_type']
        )

    async def get_multi_note_summary(self, note_ids: List[str]) -> str:
        notes_data = []
        for note_id in note_ids:
            note = self.notes_storage.get(note_id)
            if note:
                notes_data.append({
                    "title": note['title'],
                    "content": note['content'],
                    "file_type": note['file_type']
                })
        if not notes_data:
            raise ValueError("No notes found")
        return await self.llm_service.summarize_multiple_notes(notes_data)