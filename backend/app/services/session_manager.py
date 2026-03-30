import os
import time
from typing import Dict
from app.services.vector_store import VectorStore

SESSION_TIMEOUT = int(os.getenv("SESSION_TIMEOUT_SECONDS", str(24 * 60 * 60)))


class SessionData:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.vector_store = VectorStore(user_id)
        self.last_active = time.time()

    def touch(self):
        self.last_active = time.time()

    def is_expired(self) -> bool:
        return (time.time() - self.last_active) > SESSION_TIMEOUT


class SessionManager:
    _instance = None
    _sessions: Dict[str, SessionData] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SessionManager, cls).__new__(cls)
        return cls._instance

    def get_or_create(self, user_id: str) -> SessionData:
        self._cleanup_expired()
        if user_id not in self._sessions:
            self._sessions[user_id] = SessionData(user_id)
        session = self._sessions[user_id]
        session.touch()
        return session

    def _cleanup_expired(self):
        expired = [uid for uid, s in self._sessions.items() if s.is_expired()]
        for uid in expired:
            del self._sessions[uid]

    def active_sessions(self) -> int:
        return len(self._sessions)