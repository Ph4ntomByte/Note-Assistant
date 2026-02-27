from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.llm_service import LLMService
from typing import List, Dict

class RAGService:
    
    def __init__(self, notes_storage):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.llm_service = LLMService()
        self.notes_storage = notes_storage
    
    async def retrieve_relevant_chunks(
        self,
        query: str,
        k: int = 5
    ) -> List[Dict[str, str]]:
        query_embedding = self.embedding_service.encode_single(query)
        search_results = self.vector_store.search(query_embedding, k=k)
        
        chunks_data = []
        for chunk_id, similarity in search_results:
            note_id = chunk_id.split('_chunk_')[0]
            chunk_index = int(chunk_id.split('_chunk_')[1])
            
            note = self.notes_storage.get(note_id)
            if note and 'chunks' in note:
                if chunk_index < len(note['chunks']):
                    chunks_data.append({
                        "note_id": note_id,
                        "title": note['title'],
                        "content": note['chunks'][chunk_index],
                        "similarity": similarity,
                        "file_type": note['file_type']
                    })
        
        return chunks_data
    
    async def answer_question(
        self,
        question: str,
        k: int = 5
    ) -> Dict[str, any]:
        relevant_chunks = await self.retrieve_relevant_chunks(question, k)
        
        if not relevant_chunks:
            return {
                "answer": "I couldn't find any relevant information in your notes to answer this question.",
                "sources": [],
                "confidence": 0.0
            }
        
        answer = await self.llm_service.answer_question(question, relevant_chunks)
        
        sources = []
        seen_notes = set()
        for chunk in relevant_chunks:
            if chunk["note_id"] not in seen_notes:
                sources.append({
                    "note_id": chunk["note_id"],
                    "title": chunk["title"],
                    "file_type": chunk["file_type"],
                    "similarity": chunk["similarity"]
                })
                seen_notes.add(chunk["note_id"])
        
        avg_similarity = sum(c["similarity"] for c in relevant_chunks) / len(relevant_chunks)
        
        return {
            "answer": answer,
            "sources": sources,
            "confidence": avg_similarity,
            "chunks_used": len(relevant_chunks)
        }
    
    async def get_note_summary(
        self,
        note_id: str
    ) -> str:
        note = self.notes_storage.get(note_id)
        
        if not note:
            raise ValueError("Note not found")
        
        summary = await self.llm_service.summarize_note(
            note['title'],
            note['content'],
            note['file_type']
        )
        
        return summary
    
    async def get_multi_note_summary(
        self,
        note_ids: List[str]
    ) -> str:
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
        
        summary = await self.llm_service.summarize_multiple_notes(notes_data)
        
        return summary