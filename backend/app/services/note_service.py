from app.services.embedding_service import EmbeddingService
from app.services.vector_store import VectorStore
from app.services.chunking_service import ChunkingService
from app.services.notes_storage import NotesStorage
from typing import List, Dict, Optional


class NoteService:

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.chunking_service = ChunkingService()
        self.storage = NotesStorage()

    async def create_note_with_embeddings(self, note_data: Dict) -> Dict:
        if 'tags' not in note_data:
            note_data['tags'] = []

        chunks = self.chunking_service.chunk_text(note_data['content'])

        if chunks:
            embeddings = self.embedding_service.encode(chunks)
            chunk_ids = [f"{note_data['id']}_chunk_{idx}" for idx in range(len(chunks))]
            self.vector_store.add_vectors(embeddings, chunk_ids)
            note_data['chunks'] = chunks

        self.storage.add(note_data['id'], note_data)
        return note_data

    async def reprocess_note(self, note_id: str) -> Optional[Dict]:
        note = self.storage.get(note_id)
        if not note:
            return None

        self.vector_store.remove_vectors_by_note_id(note_id)

        chunks = self.chunking_service.chunk_text(note['content'])
        if chunks:
            embeddings = self.embedding_service.encode(chunks)
            chunk_ids = [f"{note_id}_chunk_{idx}" for idx in range(len(chunks))]
            self.vector_store.add_vectors(embeddings, chunk_ids)

        note['chunks'] = chunks
        self.storage._notes[note_id] = note
        return {**note, "chunk_count": len(chunks)}

    async def reprocess_all_notes(self) -> Dict:
        notes = self.storage.get_all()
        total = len(notes)
        processed = 0

        for note in notes:
            result = await self.reprocess_note(note['id'])
            if result:
                processed += 1

        return {"processed": processed, "total": total}

    async def get_all_notes(self) -> List[Dict]:
        return self.storage.get_all()

    async def get_note_by_id(self, note_id: str) -> Optional[Dict]:
        return self.storage.get(note_id)

    async def delete_note(self, note_id: str) -> bool:
        deleted = self.storage.delete(note_id)
        if deleted:
            self.vector_store.remove_vectors_by_note_id(note_id)
        return deleted

    async def update_tags(self, note_id: str, tags: List[str]) -> Optional[Dict]:
        cleaned = list(dict.fromkeys(
            t.strip().lower() for t in tags if t.strip()
        ))
        return self.storage.update_tags(note_id, cleaned)

    async def update_title(self, note_id: str, title: str) -> Optional[Dict]:
        return self.storage.update_title(note_id, title.strip())

    async def keyword_search(self, query: str, tags: Optional[List[str]] = None) -> List[Dict]:
        return self.storage.search(query, tags=tags)

    async def semantic_search(self, query: str, k: int = 5, tags: Optional[List[str]] = None) -> List[Dict]:
        query_embedding = self.embedding_service.encode_single(query)
        search_results = self.vector_store.search(query_embedding, k=k)

        results = []
        for chunk_id, similarity in search_results:
            note_id = chunk_id.split('_chunk_')[0]
            chunk_index = int(chunk_id.split('_chunk_')[1])

            note = self.storage.get(note_id)
            if not note or 'chunks' not in note:
                continue
            if chunk_index >= len(note['chunks']):
                continue
            if tags:
                note_tags = note.get('tags', [])
                if not all(t in note_tags for t in tags):
                    continue

            results.append({
                "note_id": note_id,
                "title": note['title'],
                "chunk_content": note['chunks'][chunk_index],
                "similarity_score": similarity,
                "file_type": note['file_type'],
                "tags": note.get('tags', [])
            })

        return results
