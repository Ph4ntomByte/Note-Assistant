from typing import Dict, List, Optional


class GuestStorage:
    _sessions: Dict[str, Dict[str, Dict]] = {}

    def __init__(self, session_id: str):
        self.session_id = session_id
        if session_id not in GuestStorage._sessions:
            GuestStorage._sessions[session_id] = {}

    @property
    def _notes(self) -> Dict[str, Dict]:
        return GuestStorage._sessions[self.session_id]

    def add(self, note_id: str, note_data: Dict) -> None:
        self._notes[note_id] = note_data

    def get(self, note_id: str) -> Optional[Dict]:
        return self._notes.get(note_id)

    def get_all(self) -> List[Dict]:
        return sorted(self._notes.values(), key=lambda x: x.get('upload_date', ''), reverse=True)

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

    def update_chunks(self, note_id: str, chunks: List[str]) -> Optional[Dict]:
        note = self._notes.get(note_id)
        if not note:
            return None
        self._notes[note_id]['chunks'] = chunks
        return self._notes[note_id]

    def search(self, query: str, tags: Optional[List[str]] = None) -> List[Dict]:
        query_lower = query.lower()
        results = []
        for note in self._notes.values():
            if tags:
                if not all(t in note.get('tags', []) for t in tags):
                    continue
            if query_lower:
                if not (
                    query_lower in note['title'].lower() or
                    query_lower in note['content'].lower() or
                    any(query_lower in t for t in note.get('tags', []))
                ):
                    continue
            results.append(note)
        return sorted(results, key=lambda x: x.get('upload_date', ''), reverse=True)