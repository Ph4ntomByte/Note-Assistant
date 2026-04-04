import pytest
from unittest.mock import MagicMock
from app.services.guest_storage import GuestStorage
from app.services.note_service import NoteService


@pytest.fixture
def tmp_data_dir(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    return tmp_path


@pytest.fixture
def note_service_override(tmp_data_dir):
    GuestStorage._sessions = {}
    storage = GuestStorage(session_id="test")
    return NoteService(storage=storage)