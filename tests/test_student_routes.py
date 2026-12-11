from datetime import UTC, datetime
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from student_api.auth.dependencies import get_current_user
from student_api.db.session import get_db
from student_api.dependencies.redis import get_redis_client
from student_api.main import app
from student_api.models.students import Student
from student_api.routers import students as students_router


class _UniqueViolation(Exception):
    sqlstate = "23505"


@pytest.fixture
def client():
    db = Mock()
    redis = Mock()
    redis.get = AsyncMock(return_value=None)
    redis.set = AsyncMock(return_value=True)
    redis.eval = AsyncMock(return_value=1)
    redis.delete = AsyncMock()

    async def empty_scan_iter(**kwargs):
        if False:
            yield None

    redis.scan_iter = Mock(side_effect=empty_scan_iter)
    previous_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_current_user] = lambda: Mock(
        is_active=True, role="admin"
    )
    app.dependency_overrides[get_redis_client] = lambda: redis

    try:
        with TestClient(app) as test_client:
            yield test_client, db, redis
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
    test_client, db, _ = client
    db.scalars.return_value.first.return_value = _student()

    response = test_client.get("/students/1")

    assert response.status_code == 200
    assert response.json()["student_id"] == 1
    assert response.json()["email"] == "alex@example.com"


def test_get_student_returns_404_when_missing(client):
    test_client, db, _ = client
    db.scalars.return_value.first.return_value = None

    response = test_client.get("/students/404")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "Item not found"


def test_list_students_returns_paginated_results(client):
    test_client, db, redis = client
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
    redis.eval.assert_awaited_once()


def test_list_students_returns_cached_results_without_querying_db(client):
    test_client, db, redis = client
    redis.get.return_value = (
        '{"total":1,"items":[{"student_id":1,"name":"Alex Doe",'
        '"email":"alex@example.com","age":20,"department":"Engineering",'
        '"created_at":"2026-01-01T00:00:00Z"}],"limit":10,"offset":0}'
    )

    response = test_client.get("/students")

    assert response.status_code == 200
    assert response.json()["items"][0]["student_id"] == 1
    db.scalars.assert_not_called()
    redis.set.assert_not_awaited()


def test_list_students_waiting_for_lock_uses_cache_populated_by_owner(client):
    test_client, db, redis = client
    cached_response = (
        '{"total":1,"items":[{"student_id":1,"name":"Alex Doe",'
        '"email":"alex@example.com","age":20,"department":"Engineering",'
        '"created_at":"2026-01-01T00:00:00Z"}],"limit":10,"offset":0}'
    )
    redis.get.side_effect = [None, cached_response]
    redis.set.return_value = None

    response = test_client.get("/students")

    assert response.status_code == 200
    assert response.json()["items"][0]["student_id"] == 1
    db.scalars.assert_not_called()


def test_list_students_falls_back_to_db_when_lock_wait_times_out(
    client, monkeypatch
):
    test_client, db, redis = client
    db.scalars.return_value.all.return_value = []
    db.scalar.return_value = 0
    redis.set.return_value = None
    monkeypatch.setattr(students_router, "LOCK_WAIT_TIMEOUT_SECONDS", 0.01)
    monkeypatch.setattr(students_router, "LOCK_POLL_INTERVAL_SECONDS", 0.001)

    response = test_client.get("/students")

    assert response.status_code == 200
    assert response.json() == {"total": 0, "items": [], "limit": 10, "offset": 0}
    db.scalars.assert_called_once()


def test_create_student_returns_created_student(client):
    test_client, db, _ = client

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
    test_client, db, _ = client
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
    test_client, _, _ = client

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
