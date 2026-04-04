import pytest
from fastapi.testclient import TestClient
from app.services.guest_storage import GuestStorage
from app.services.note_service import NoteService
from app.api.deps import get_note_service


@pytest.fixture
def client(tmp_data_dir):
    GuestStorage._sessions = {}
    storage = GuestStorage(session_id="test")
    svc = NoteService(storage=storage)
    from main import app
    app.dependency_overrides[get_note_service] = lambda: svc
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_get_config_returns_200(client):
    res = client.get("/api/config/")
    assert res.status_code == 200


def test_get_config_has_chunk_size(client):
    res = client.get("/api/config/")
    assert "chunk_size" in res.json()


def test_get_config_has_overlap(client):
    res = client.get("/api/config/")
    assert "overlap" in res.json()


def test_patch_config_returns_200(client):
    res = client.patch("/api/config/", json={"chunk_size": 600, "overlap": 60})
    assert res.status_code == 200


def test_patch_config_updates_chunk_size(client):
    client.patch("/api/config/", json={"chunk_size": 800, "overlap": 80})
    res = client.get("/api/config/")
    assert res.json()["chunk_size"] == 800


def test_patch_config_updates_overlap(client):
    client.patch("/api/config/", json={"chunk_size": 800, "overlap": 75})
    res = client.get("/api/config/")
    assert res.json()["overlap"] == 75


def test_patch_config_overlap_larger_than_chunk_size_returns_400(client):
    res = client.patch("/api/config/", json={"chunk_size": 100, "overlap": 200})
    assert res.status_code == 400


def test_patch_config_missing_fields_returns_422(client):
    res = client.patch("/api/config/", json={})
    assert res.status_code == 422