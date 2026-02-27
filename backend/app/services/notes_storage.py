from typing import Dict, List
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
    
    def get(self, note_id: str) -> Dict:
        return self._notes.get(note_id)
    
    def get_all(self) -> List[Dict]:
        return list(self._notes.values())
    
    def delete(self, note_id: str) -> bool:
        if note_id in self._notes:
            del self._notes[note_id]
            return True
        return False
    
    def search(self, query: str) -> List[Dict]:
        query_lower = query.lower()
        results = []
        
        for note in self._notes.values():
            if (query_lower in note['title'].lower() or 
                query_lower in note['content'].lower()):
                results.append(note)
        
        return sorted(results, key=lambda x: x['upload_date'], reverse=True)