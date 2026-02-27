from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.chunking_service import ChunkingService
from app.services.notes_storage import NotesStorage
from typing import List, Dict
from datetime import datetime

class NoteService:
    
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.chunking_service = ChunkingService()
        self.storage = NotesStorage()
    
    async def create_note_with_embeddings(
        self, 
        note_data: Dict
    ) -> Dict:
        chunks = self.chunking_service.chunk_text(note_data['content'])
        
        if chunks:
            embeddings = self.embedding_service.encode(chunks)
            
            chunk_ids = []
            for idx in range(len(chunks)):
                chunk_id = f"{note_data['id']}_chunk_{idx}"
                chunk_ids.append(chunk_id)
            
            self.vector_store.add_vectors(embeddings, chunk_ids)
            note_data['chunks'] = chunks
        
        self.storage.add(note_data['id'], note_data)
        return note_data
    
    async def get_all_notes(self) -> List[Dict]:
        return self.storage.get_all()
    
    async def get_note_by_id(self, note_id: str) -> Dict:
        return self.storage.get(note_id)
    
    async def delete_note(self, note_id: str) -> bool:
        deleted = self.storage.delete(note_id)
        if deleted:
            self.vector_store.remove_vectors_by_note_id(note_id)
        return deleted
    
    async def keyword_search(self, query: str) -> List[Dict]:
        return self.storage.search(query)
    
    async def semantic_search(
        self, 
        query: str, 
        k: int = 5
    ) -> List[Dict]:
        query_embedding = self.embedding_service.encode_single(query)
        search_results = self.vector_store.search(query_embedding, k=k)
        
        results = []
        for chunk_id, similarity in search_results:
            note_id = chunk_id.split('_chunk_')[0]
            chunk_index = int(chunk_id.split('_chunk_')[1])
            
            note = self.storage.get(note_id)
            if note and 'chunks' in note:
                if chunk_index < len(note['chunks']):
                    results.append({
                        "note_id": note_id,
                        "title": note['title'],
                        "chunk_content": note['chunks'][chunk_index],
                        "similarity_score": similarity,
                        "file_type": note['file_type']
                    })
        
        return results
