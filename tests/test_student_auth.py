import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import Mock

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Select

from student_api.auth.token_security import create_access_token
from student_api.core.config import settings
from student_api.db.session import get_db
from student_api.main import app
from student_api.models.students import Student
from student_api.models.users import User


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


def _expired_token() -> str:
    now = datetime.now(UTC)
    return jwt.encode(
        {
            "sub": "42",
            "iat": (now - timedelta(minutes=2)).timestamp(),
            "exp": (now - timedelta(minutes=1)).timestamp(),
            "jti": str(uuid.uuid4()),
            "iss": settings.JWT_ISSUER,
            "aud": settings.JWT_AUDIENCE,
        },
        settings.SIGNING_SECRET,
        settings.JWT_ALGORITHM,
    )


def _user(*, is_active: bool = True) -> User:
    return User(
        user_id=42,
        email="active-student@example.com",
        password_hash="unused",
        role="student",
        is_active=is_active,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        updated_at=datetime(2026, 1, 1, tzinfo=UTC),
    )


def _student() -> Student:
    return Student(
        student_id=1,
        name="Alex Doe",
        email="alex@example.com",
        age=20,
        department="Engineering",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("GET", "/students", None),
        ("GET", "/students/1", None),
        (
            "POST",
            "/students",
            {
                "name": "Sam Doe",
                "email": "sam@example.com",
                "age": 22,
                "department": "Science",
            },
        ),
    ],
)
def test_student_routes_require_authorization(client_and_db, method, path, body):
    client, db = client_and_db

    response = client.request(method, path, json=body)

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    db.scalars.assert_not_called()


def test_malformed_token_is_rejected(client_and_db):
    client, _ = client_and_db

    response = client.get("/students/1", headers={"Authorization": "Bearer malformed"})

    assert response.status_code == 401


def test_expired_token_is_rejected(client_and_db):
    client, _ = client_and_db

    response = client.get(
        "/students/1", headers={"Authorization": f"Bearer {_expired_token()}"}
    )

    assert response.status_code == 401


def test_active_student_token_allows_request(client_and_db):
    client, db = client_and_db
    db.scalars.side_effect = [
        Mock(first=Mock(return_value=_user())),
        Mock(first=Mock(return_value=_student())),
    ]

    response = client.get(
        "/students/1",
        headers={"Authorization": f"Bearer {create_access_token(42)}"},
    )

    assert response.status_code == 200
    assert response.json()["student_id"] == 1
    user_query = db.scalars.call_args_list[0].args[0]
    assert isinstance(user_query, Select)
    assert list(user_query.compile().params.values()) == [42]


def test_inactive_user_token_is_rejected(client_and_db):
    client, db = client_and_db
    db.scalars.return_value.first.return_value = _user(is_active=False)

    response = client.get(
        "/students/1",
        headers={"Authorization": f"Bearer {create_access_token(42)}"},
    )

    assert response.status_code == 401
