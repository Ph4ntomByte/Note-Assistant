import pytest
from unittest.mock import MagicMock, patch
from app.services.auth_service import (
    hash_password, verify_password, create_access_token, decode_token,
    register_user, authenticate_user, get_user_by_username,
    get_user_by_email, get_user_by_id
)


def test_hash_password_returns_string():
    result = hash_password("secret")
    assert isinstance(result, str)
    assert result != "secret"


def test_verify_password_correct():
    hashed = hash_password("mypassword")
    assert verify_password("mypassword", hashed) is True


def test_verify_password_wrong():
    hashed = hash_password("mypassword")
    assert verify_password("wrong", hashed) is False


def test_create_access_token_returns_string():
    token = create_access_token("user-123")
    assert isinstance(token, str)
    assert len(token) > 0


def test_decode_token_returns_user_id():
    token = create_access_token("user-123")
    assert decode_token(token) == "user-123"


def test_decode_token_invalid_returns_none():
    assert decode_token("not.a.valid.token") is None


def test_decode_token_empty_returns_none():
    assert decode_token("") is None


def test_get_user_by_username(tmp_path):
    db = MagicMock()
    user = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user
    result = get_user_by_username(db, "alice")
    assert result is user


def test_get_user_by_username_not_found():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None
    assert get_user_by_username(db, "nobody") is None


def test_get_user_by_email():
    db = MagicMock()
    user = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user
    assert get_user_by_email(db, "a@b.com") is user


def test_get_user_by_id():
    db = MagicMock()
    user = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user
    assert get_user_by_id(db, "uid-1") is user


def test_register_user_creates_and_returns_user():
    db = MagicMock()
    db.refresh = MagicMock()
    result = register_user(db, "alice", "alice@test.com", "password123")
    db.add.assert_called_once()
    db.commit.assert_called_once()
    assert result is not None


def test_authenticate_user_correct_password():
    db = MagicMock()
    user = MagicMock()
    user.hashed_password = hash_password("secret")
    db.query.return_value.filter.return_value.first.return_value = user
    result = authenticate_user(db, "alice", "secret")
    assert result is user


def test_authenticate_user_wrong_password():
    db = MagicMock()
    user = MagicMock()
    user.hashed_password = hash_password("secret")
    db.query.return_value.filter.return_value.first.return_value = user
    assert authenticate_user(db, "alice", "wrong") is None


def test_authenticate_user_not_found():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None
    assert authenticate_user(db, "nobody", "pass") is None