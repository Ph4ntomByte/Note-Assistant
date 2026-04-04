from typing import Dict, List, Optional
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class GuestStorage:
    _sessions: Dict[str, Dict] = {}

    def __init__(self, session_id: str):
        self.session_id = session_id
        if session_id not in GuestStorage._sessions:
            GuestStorage._sessions[session_id] = {"notes": {}, "embeddings": {}}

    @property
    def _notes(self) -> Dict:
        return GuestStorage._sessions[self.session_id]["notes"]

    @property
    def _embeddings(self) -> Dict:
        # {chunk_id: (note_id, chunk_index, embedding)}
        return GuestStorage._sessions[self.session_id]["embeddings"]

    def add(self, note_id: str, note_data: Dict) -> None:
        self._notes[note_id] = note_data
        embeddings = note_data.get("embeddings", [])
        chunks = note_data.get("chunks", [])
        for i, emb in enumerate(embeddings):
            if i < len(chunks):
                self._embeddings[f"{note_id}_chunk_{i}"] = (note_id, i, emb)

    def _serialize(self, note: Dict) -> Dict:
        return {k: v for k, v in note.items() if k != "embeddings"}

    def get(self, note_id: str) -> Optional[Dict]:
        note = self._notes.get(note_id)
        return self._serialize(note) if note else None

    def get_all(self) -> List[Dict]:
        notes = sorted(self._notes.values(), key=lambda x: x.get('upload_date', ''), reverse=True)
        return [self._serialize(n) for n in notes]

    def delete(self, note_id: str) -> bool:
        if note_id not in self._notes:
            return False
        del self._notes[note_id]
        to_delete = [k for k in self._embeddings if k.startswith(note_id)]
        for k in to_delete:
            del self._embeddings[k]
        return True

    def update_tags(self, note_id: str, tags: List[str]) -> Optional[Dict]:
        if note_id not in self._notes:
            return None
        self._notes[note_id]['tags'] = tags
        return self._serialize(self._notes[note_id])

    def update_title(self, note_id: str, title: str) -> Optional[Dict]:
        if note_id not in self._notes:
            return None
        self._notes[note_id]['title'] = title
        return self._serialize(self._notes[note_id])

    def update_chunks(self, note_id: str, chunks: List[str], embeddings: List = None) -> Optional[Dict]:
        if note_id not in self._notes:
            return None
        self._notes[note_id]['chunks'] = chunks
        to_delete = [k for k in self._embeddings if k.startswith(note_id)]
        for k in to_delete:
            del self._embeddings[k]
        if embeddings is not None and len(embeddings) > 0:
            for i, emb in enumerate(embeddings):
                if i < len(chunks):
                    self._embeddings[f"{note_id}_chunk_{i}"] = (note_id, i, emb)
        return self._serialize(self._notes[note_id])

    def semantic_search(self, query_embedding: np.ndarray, k: int = 5,
                        tags: Optional[List[str]] = None) -> List[Dict]:
        if not self._embeddings:
            return []

        chunk_ids = list(self._embeddings.keys())
        vectors = np.array([self._embeddings[c][2] for c in chunk_ids])
        sims = cosine_similarity(query_embedding.reshape(1, -1), vectors)[0]
        top_indices = np.argsort(sims)[::-1]

        seen = set()
        results = []
        for idx in top_indices:
            if len(results) >= k:
                break
            note_id, chunk_index, _ = self._embeddings[chunk_ids[idx]]
            if note_id in seen:
                continue
            note = self._notes.get(note_id)
            if not note:
                continue
            if tags and not all(t in note.get('tags', []) for t in tags):
                continue
            results.append({
                "note_id": note_id,
                "title": note['title'],
                "chunk_content": note['chunks'][chunk_index],
                "similarity_score": float(sims[idx]),
                "file_type": note['file_type'],
                "tags": note.get('tags', []),
            })
            seen.add(note_id)

        return results

    def search(self, query: str, tags: Optional[List[str]] = None) -> List[Dict]:
        query_lower = query.lower()
        results = []
        for note in self._notes.values():
            if tags and not all(t in note.get('tags', []) for t in tags):
                continue
            if query_lower:
                if not (
                    query_lower in note['title'].lower() or
                    query_lower in note['content'].lower() or
                    any(query_lower in t for t in note.get('tags', []))
                ):
                    continue
            results.append(self._serialize(note))
        return sorted(results, key=lambda x: x.get('upload_date', ''), reverse=True)