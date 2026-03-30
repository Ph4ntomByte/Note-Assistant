from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from app.models import Note


def _to_dict(note: Note) -> Dict:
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
        "chunks": note.chunks or [],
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
            chunks=note_data.get("chunks", []),
        )
        self.db.add(note)
        self.db.commit()
        self.db.refresh(note)

    def get(self, note_id: str) -> Optional[Dict]:
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.user_id == self.user_id
        ).first()
        return _to_dict(note) if note else None

    def get_all(self) -> List[Dict]:
        notes = self.db.query(Note).filter(
            Note.user_id == self.user_id
        ).order_by(Note.upload_date.desc()).all()
        return [_to_dict(n) for n in notes]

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
        return _to_dict(note)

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
        return _to_dict(note)

    def update_chunks(self, note_id: str, chunks: List[str]) -> Optional[Dict]:
        note = self.db.query(Note).filter(
            Note.id == note_id,
            Note.user_id == self.user_id
        ).first()
        if not note:
            return None
        note.chunks = chunks
        self.db.commit()
        self.db.refresh(note)
        return _to_dict(note)

    def search(self, query: str, tags: Optional[List[str]] = None) -> List[Dict]:
        q = self.db.query(Note).filter(Note.user_id == self.user_id)
        notes = q.order_by(Note.upload_date.desc()).all()

        query_lower = query.lower()
        results = []
        for note in notes:
            if tags:
                note_tags = note.tags or []
                if not all(t in note_tags for t in tags):
                    continue
            if query_lower:
                if not (
                    query_lower in note.title.lower() or
                    query_lower in note.content.lower() or
                    any(query_lower in t for t in (note.tags or []))
                ):
                    continue
            results.append(_to_dict(note))
        return results