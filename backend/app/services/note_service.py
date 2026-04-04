from app.services.embedding_service import EmbeddingService
from app.services.chunking_service import ChunkingService
from typing import List, Dict, Optional, Union
from app.services.notes_storage import NotesStorage
from app.services.guest_storage import GuestStorage


class NoteService:

    def __init__(self, storage: Union[NotesStorage, GuestStorage]):
        self.embedding_service = EmbeddingService()
        self.chunking_service = ChunkingService()
        self.storage = storage

    async def create_note_with_embeddings(self, note_data: Dict) -> Dict:
        if 'tags' not in note_data:
            note_data['tags'] = []

        chunks = self.chunking_service.chunk_text(note_data['content'])
        if chunks:
            embeddings = self.embedding_service.encode(chunks)
            note_data['chunks'] = chunks
            note_data['embeddings'] = embeddings

        self.storage.add(note_data['id'], note_data)
        return self.storage.get(note_data['id'])

    async def reprocess_note(self, note_id: str) -> Optional[Dict]:
        note = self.storage.get(note_id)
        if not note:
            return None

        chunks = self.chunking_service.chunk_text(note['content'])
        embeddings = self.embedding_service.encode(chunks) if len(chunks) > 0 else []
        updated = self.storage.update_chunks(note_id, chunks, embeddings)
        return {**updated, "chunk_count": len(chunks)} if updated else None

    async def reprocess_all_notes(self) -> Dict:
        notes = self.storage.get_all()
        processed = 0
        for note in notes:
            result = await self.reprocess_note(note['id'])
            if result:
                processed += 1
        return {"processed": processed, "total": len(notes)}

    async def get_all_notes(self) -> List[Dict]:
        return self.storage.get_all()

    async def get_note_by_id(self, note_id: str) -> Optional[Dict]:
        return self.storage.get(note_id)

    async def delete_note(self, note_id: str) -> bool:
        return self.storage.delete(note_id)

    async def update_tags(self, note_id: str, tags: List[str]) -> Optional[Dict]:
        cleaned = list(dict.fromkeys(t.strip().lower() for t in tags if t.strip()))
        return self.storage.update_tags(note_id, cleaned)

    async def update_title(self, note_id: str, title: str) -> Optional[Dict]:
        return self.storage.update_title(note_id, title.strip())

    async def keyword_search(self, query: str, tags: Optional[List[str]] = None) -> List[Dict]:
        return self.storage.search(query, tags=tags)

    async def semantic_search(self, query: str, k: int = 5,
                              tags: Optional[List[str]] = None) -> List[Dict]:
        query_embedding = self.embedding_service.encode_single(query)
        return self.storage.semantic_search(query_embedding, k=k, tags=tags)