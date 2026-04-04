import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from app.api.deps import get_note_service
from app.services.guest_storage import GuestStorage
from app.services.note_service import NoteService


@pytest.fixture
def client(tmp_data_dir):
    GuestStorage._sessions = {}
    storage = GuestStorage(session_id="test")
    svc = NoteService(storage=storage)

    from main import app
    app.dependency_overrides[get_note_service] = lambda: svc
    yield TestClient(app)
    app.dependency_overrides.clear()


def make_user(username="alice", user_id="uid-123"):
    user = MagicMock()
    user.id = user_id
    user.username = username
    user.email = f"{username}@test.com"
    return user


# ── register ─────────────────────────────────────────────────────────────────

def test_register_returns_200(client):
    user = make_user()
    with patch("app.api.auth.get_user_by_username", return_value=None), \
         patch("app.api.auth.get_user_by_email", return_value=None), \
         patch("app.api.auth.register_user", return_value=user), \
         patch("app.api.auth.create_access_token", return_value="tok"):
        res = client.post("/api/auth/register",
                          json={"username": "alice", "email": "alice@test.com", "password": "secret123"})
        assert res.status_code == 200


def test_register_returns_token(client):
    user = make_user()
    with patch("app.api.auth.get_user_by_username", return_value=None), \
         patch("app.api.auth.get_user_by_email", return_value=None), \
         patch("app.api.auth.register_user", return_value=user), \
         patch("app.api.auth.create_access_token", return_value="tok"):
        res = client.post("/api/auth/register",
                          json={"username": "alice", "email": "alice@test.com", "password": "secret123"})
        assert res.json()["access_token"] == "tok"
        assert res.json()["username"] == "alice"


def test_register_short_username_returns_400(client):
    res = client.post("/api/auth/register",
                      json={"username": "ab", "email": "ab@test.com", "password": "secret123"})
    assert res.status_code == 400
    assert "Username" in res.json()["detail"]


def test_register_short_password_returns_400(client):
    res = client.post("/api/auth/register",
                      json={"username": "alice", "email": "alice@test.com", "password": "abc"})
    assert res.status_code == 400
    assert "Password" in res.json()["detail"]


def test_register_duplicate_username_returns_400(client):
    user = make_user()
    with patch("app.api.auth.get_user_by_username", return_value=user):
        res = client.post("/api/auth/register",
                          json={"username": "alice", "email": "alice@test.com", "password": "secret123"})
        assert res.status_code == 400
        assert "Username" in res.json()["detail"]


def test_register_duplicate_email_returns_400(client):
    user = make_user()
    with patch("app.api.auth.get_user_by_username", return_value=None), \
         patch("app.api.auth.get_user_by_email", return_value=user):
        res = client.post("/api/auth/register",
                          json={"username": "alice", "email": "alice@test.com", "password": "secret123"})
        assert res.status_code == 400
        assert "Email" in res.json()["detail"]


# ── login ─────────────────────────────────────────────────────────────────────

def test_login_returns_200(client):
    user = make_user()
    with patch("app.api.auth.authenticate_user", return_value=user), \
         patch("app.api.auth.create_access_token", return_value="tok"):
        res = client.post("/api/auth/login",
                          json={"username": "alice", "password": "secret123"})
        assert res.status_code == 200


def test_login_returns_token(client):
    user = make_user()
    with patch("app.api.auth.authenticate_user", return_value=user), \
         patch("app.api.auth.create_access_token", return_value="tok"):
        res = client.post("/api/auth/login",
                          json={"username": "alice", "password": "secret123"})
        assert res.json()["access_token"] == "tok"


def test_login_invalid_credentials_returns_401(client):
    with patch("app.api.auth.authenticate_user", return_value=None):
        res = client.post("/api/auth/login",
                          json={"username": "alice", "password": "wrong"})
        assert res.status_code == 401


def test_login_missing_fields_returns_422(client):
    res = client.post("/api/auth/login", json={"username": "alice"})
    assert res.status_code == 422