from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from student_api.auth.dependencies import get_current_user
from student_api.db.session import get_db
from student_api.main import app
from student_api.models.students import Student


class _UniqueViolation(Exception):
    sqlstate = "23505"


@pytest.fixture
def client():
    db = Mock()
    previous_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_current_user] = lambda: Mock(
        is_active=True, role="admin"
    )

    try:
        with TestClient(app) as test_client:
            yield test_client, db
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)


def _student() -> Student:
    return Student(
        student_id=1,
        name="Alex Doe",
        email="alex@example.com",
        age=20,
        department="Engineering",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )


def test_get_student_returns_student(client):
    test_client, db = client
    db.scalars.return_value.first.return_value = _student()

    response = test_client.get("/students/1")

    assert response.status_code == 200
    assert response.json()["student_id"] == 1
    assert response.json()["email"] == "alex@example.com"


def test_get_student_returns_404_when_missing(client):
    test_client, db = client
    db.scalars.return_value.first.return_value = None

    response = test_client.get("/students/404")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "Item not found"


def test_list_students_returns_paginated_results(client):
    test_client, db = client
    db.scalars.return_value.all.return_value = [_student()]
    db.scalar.return_value = 1

    response = test_client.get(
        "/students", params={"department": "Engineering", "limit": 1, "offset": 0}
    )

    assert response.status_code == 200
    assert response.json() == {
        "total": 1,
        "items": [
            {
                "student_id": 1,
                "name": "Alex Doe",
                "email": "alex@example.com",
                "age": 20,
                "department": "Engineering",
                "created_at": "2026-01-01T00:00:00Z",
            }
        ],
        "limit": 1,
        "offset": 0,
    }


def test_create_student_returns_created_student(client):
    test_client, db = client

    def refresh(student):
        student.student_id = 2
        student.created_at = datetime(2026, 1, 1, tzinfo=UTC)

    db.refresh.side_effect = refresh
    response = test_client.post(
        "/students",
        json={
            "name": "Sam Doe",
            "email": "sam@example.com",
            "age": 22,
            "department": "Science",
        },
    )

    assert response.status_code == 201
    assert response.json()["student_id"] == 2
    assert response.json()["email"] == "sam@example.com"
    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()


def test_create_student_rejects_duplicate_email(client):
    test_client, db = client
    db.commit.side_effect = IntegrityError("insert student", {}, _UniqueViolation())

    response = test_client.post(
        "/students",
        json={
            "name": "Sam Doe",
            "email": "sam@example.com",
            "age": 22,
            "department": "Science",
        },
    )

    assert response.status_code == 409
    assert (
        response.json()["error"]["message"]
        == "A student with this email already exists"
    )
    db.rollback.assert_called_once()


def test_create_student_rejects_invalid_input(client):
    test_client, _ = client

    response = test_client.post(
        "/students",
        json={
            "name": "Sam Doe",
            "email": "not-an-email",
            "age": 22,
            "department": "Science",
        },
    )

    assert response.status_code == 422
