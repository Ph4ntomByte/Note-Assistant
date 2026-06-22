from typing import Dict, List, Optional
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models import Note, Chunk


def _note_to_dict(note: Note) -> Dict:
    return {
        "id": note.id,
        "user_id": note.user_id,
        "title": note.title,
        "content": note.content,
        "file_type": note.file_type,
        "size": note.size,
        "upload_date": note.upload_date.isoformat() if note.upload_date else None,
        "tags": note.tags or [],
        "file_path": note.file_path,
        "chunks": [c.content for c in note.chunks],
    }


class NotesStorage:
    def __init__(self, user_id: str, db: Session):
        self.user_id = user_id
        self.db = db

    def add(self, note_id: str, note_data: Dict) -> None:
        note = Note(
            id=note_id,
            user_id=self.user_id,
            title=note_data["title"],
            content=note_data["content"],
            file_type=note_data["file_type"],
            size=note_data["size"],
            tags=note_data.get("tags", []),
            file_path=note_data.get("file_path"),
        )
        self.db.add(note)
        self.db.flush()

        chunks = note_data.get("chunks", [])
        embeddings = note_data.get("embeddings", [])
        for i, content in enumerate(chunks):
            embedding = embeddings[i] if i < len(embeddings) else None
            chunk = Chunk(
                id=f"{note_id}_chunk_{i}",
                note_id=note_id,
                user_id=self.user_id,
                content=content,
                chunk_index=i,
                embedding=embedding.tolist() if embedding is not None else None,
            )
            self.db.add(chunk)

        self.db.commit()
        self.db.refresh(note)

    def get(self, note_id: str) -> Optional[Dict]:
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.user_id == self.user_id
        ).first()
        return _note_to_dict(note) if note else None

    def get_all(self) -> List[Dict]:
        notes = self.db.query(Note).filter(
            Note.user_id == self.user_id
        ).order_by(Note.upload_date.desc()).all()
        return [_note_to_dict(n) for n in notes]

    def delete(self, note_id: str) -> bool:
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.user_id == self.user_id
        ).first()
        if not note:
            return False
        self.db.delete(note)
        self.db.commit()
        return True

    def update_tags(self, note_id: str, tags: List[str]) -> Optional[Dict]:
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.user_id == self.user_id
        ).first()
        if not note:
            return None
        note.tags = tags
        self.db.commit()
        self.db.refresh(note)
        return _note_to_dict(note)

    def update_title(self, note_id: str, title: str) -> Optional[Dict]:
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.user_id == self.user_id
        ).first()
        if not note:
            return None
        note.title = title
        self.db.commit()
        self.db.refresh(note)
        return _note_to_dict(note)

    def update_chunks(self, note_id: str, chunks: List[str], embeddings: List = None) -> Optional[Dict]:
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.user_id == self.user_id
        ).first()
        if not note:
            return None
        # Delete existing chunks and reinsert
        self.db.query(Chunk).filter(Chunk.note_id == note_id).delete()
        for i, content in enumerate(chunks):
            embedding = embeddings[i] if embeddings is not None and len(embeddings) > 0 and i < len(embeddings) else None
            chunk = Chunk(
                id=f"{note_id}_chunk_{i}",
                note_id=note_id,
                user_id=self.user_id,
                content=content,
                chunk_index=i,
                embedding=embedding.tolist() if embedding is not None else None,
            )
            self.db.add(chunk)
        self.db.commit()
        self.db.refresh(note)
        return _note_to_dict(note)

    def semantic_search(self, query_embedding: np.ndarray, k: int = 5,
                        tags: Optional[List[str]] = None) -> List[Dict]:
        vec = query_embedding.tolist()
        # Use pgvector cosine distance operator <=>
        rows = self.db.execute(text("""
            SELECT c.id, c.note_id, c.content, c.chunk_index,
                   1 - (c.embedding <=> CAST(:vec AS vector)) AS similarity
            FROM chunks c
            JOIN notes n ON n.id = c.note_id
            WHERE c.user_id = :user_id
              AND c.embedding IS NOT NULL
            ORDER BY c.embedding <=> CAST(:vec AS vector)
            LIMIT :k
        """), {"vec": str(vec), "user_id": self.user_id, "k": k * 3}).fetchall()

        seen_notes = {}
        results = []
        for row in rows:
            note_id = row.note_id
            if note_id in seen_notes and len(results) >= k:
                continue
            note = self.db.query(Note).filter(Note.id == note_id).first()
            if not note:
                continue
            if tags and not all(t in (note.tags or []) for t in tags):
                continue
            results.append({
                "note_id": note_id,
                "title": note.title,
                "chunk_content": row.content,
                "similarity_score": float(row.similarity),
                "file_type": note.file_type,
                "tags": note.tags or [],
            })
            seen_notes[note_id] = True
            if len(results) >= k:
                break

        return results

    def search(self, query: str, tags: Optional[List[str]] = None) -> List[Dict]:
        notes = self.db.query(Note).filter(
            Note.user_id == self.user_id
        ).order_by(Note.upload_date.desc()).all()

        query_lower = query.lower()
        results = []
        for note in notes:
            if tags and not all(t in (note.tags or []) for t in tags):
                continue
            if query_lower:
                if not (
                    query_lower in note.title.lower() or
                    query_lower in note.content.lower() or
                    any(query_lower in t for t in (note.tags or []))
                ):
                    continue
            results.append(_note_to_dict(note))
        return results