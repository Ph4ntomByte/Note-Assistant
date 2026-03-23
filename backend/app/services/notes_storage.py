from typing import Dict, List, Optional
from datetime import datetime

class NotesStorage:
    _instance = None
    _notes = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NotesStorage, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if self._notes is None:
            self._notes = {}

    def add(self, note_id: str, note_data: Dict) -> None:
        self._notes[note_id] = note_data

    def get(self, note_id: str) -> Optional[Dict]:
        return self._notes.get(note_id)

    def get_all(self) -> List[Dict]:
        return list(self._notes.values())

    def delete(self, note_id: str) -> bool:
        if note_id in self._notes:
            del self._notes[note_id]
            return True
        return False

    def update_tags(self, note_id: str, tags: List[str]) -> Optional[Dict]:
        note = self._notes.get(note_id)
        if not note:
            return None
        self._notes[note_id]['tags'] = tags
        return self._notes[note_id]

    def update_title(self, note_id: str, title: str) -> Optional[Dict]:
        note = self._notes.get(note_id)
        if not note:
            return None
        self._notes[note_id]['title'] = title
        return self._notes[note_id]

    def search(self, query: str, tags: Optional[List[str]] = None) -> List[Dict]:
        query_lower = query.lower()
        results = []

        for note in self._notes.values():
            if tags:
                note_tags = note.get('tags', [])
                if not all(t in note_tags for t in tags):
                    continue
            if query_lower:
                if not (
                    query_lower in note['title'].lower() or
                    query_lower in note['content'].lower() or
                    any(query_lower in t for t in note.get('tags', []))
                ):
                    continue
            results.append(note)

        return sorted(results, key=lambda x: x['upload_date'], reverse=True)