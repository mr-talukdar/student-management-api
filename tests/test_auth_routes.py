from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from student_api.auth.password_security import hash_pw
from student_api.auth.token_security import decode_access_token
from student_api.db.session import get_db
from student_api.main import app
from student_api.models.users import User

PASSWORD = "correct horse battery staple"
PASSWORD_HASH = hash_pw(PASSWORD)
NOW = datetime(2026, 1, 1, tzinfo=UTC)


@pytest.fixture
def client_and_db():
    db = Mock()
    previous_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = lambda: db

    try:
        with TestClient(app) as client:
            yield client, db
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)


def _user(*, is_active: bool = True) -> User:
    return User(
        user_id=42,
        email="user@example.com",
        password_hash=PASSWORD_HASH,
        role="student",
        is_active=is_active,
        created_at=NOW,
        updated_at=NOW,
    )


def test_register_user_returns_created(client_and_db):
    client, db = client_and_db

    def refresh(user):
        user.user_id = 42
        user.created_at = NOW
        user.updated_at = NOW

    db.refresh.side_effect = refresh
    response = client.post(
        "/auth/register",
        json={"email": "USER@example.com", "password": PASSWORD},
    )

    assert response.status_code == 201
    assert response.json()["user_id"] == 42
    assert response.json()["email"] == "user@example.com"
    assert response.json()["is_active"] is True
    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()


def test_register_duplicate_email_returns_conflict(client_and_db):
    client, db = client_and_db
    db.commit.side_effect = IntegrityError(
        "insert user", {}, SimpleNamespace(sqlstate="23505")
    )

    response = client.post(
        "/auth/register",
        json={"email": "user@example.com", "password": PASSWORD},
    )

    assert response.status_code == 409
    assert response.json()["error"]["message"] == "User Already exists"
    db.rollback.assert_called_once()


def test_login_with_correct_credentials_returns_bearer_token(client_and_db):
    client, db = client_and_db
    db.scalar.return_value = _user()

    response = client.post(
        "/auth/login",
        json={"email": "user@example.com", "password": PASSWORD},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    decoded = decode_access_token(body["access_token"])
    assert decoded.claims.sub == "42"


def test_login_with_incorrect_password_returns_unauthorized(client_and_db):
    client, db = client_and_db
    db.scalar.return_value = _user()

    response = client.post(
        "/auth/login",
        json={"email": "user@example.com", "password": "incorrect password"},
    )

    assert response.status_code == 401


def test_login_with_inactive_account_returns_unauthorized(client_and_db):
    client, db = client_and_db
    db.scalar.return_value = _user(is_active=False)

    response = client.post(
        "/auth/login",
        json={"email": "user@example.com", "password": PASSWORD},
    )

    assert response.status_code == 401
