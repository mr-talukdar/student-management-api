from datetime import UTC, datetime
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError

from student_api.auth.token_security import create_access_token
from student_api.db.session import get_db
from student_api.dependencies.http import get_http_client
from student_api.main import app
from student_api.models.users import User
from student_api.schemas.integrations import Error, IntegrationResponse
from student_api.services import insights_sc


class _UniqueViolation(Exception):
    sqlstate = "23505"


@pytest.fixture
def client_and_db():
    db = Mock()
    db.scalars.return_value.first.return_value = User(
        user_id=42,
        email="active-student@example.com",
        password_hash="unused",
        role="student",
        is_active=True,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        updated_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    def refresh(student):
        student.student_id = 7
        student.created_at = datetime(2026, 1, 1, tzinfo=UTC)

    db.refresh.side_effect = refresh
    previous_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_http_client] = lambda: Mock()

    try:
        with TestClient(app) as test_client:
            yield test_client, db
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)


def _headers(token: str | None = None):
    token = token or create_access_token(42)
    return {"Authorization": f"Bearer {token}"}


def _student_payload():
    return {
        "name": "Sam Doe",
        "email": "sam@example.com",
        "age": 22,
        "department": "Science",
    }


def _mock_integrations(monkeypatch, *, profile_success: bool, attendance_success: bool):
    profile = IntegrationResponse(
        success=profile_success,
        data={"id": 7} if profile_success else None,
        error=None if profile_success else Error(code="503", message="Unavailable"),
    )
    attendance = IntegrationResponse(
        success=attendance_success,
        data={"total_tasks": 1} if attendance_success else None,
        error=None if attendance_success else Error(code="503", message="Unavailable"),
    )
    get_user = AsyncMock(return_value=profile)
    get_attendance_stats = AsyncMock(return_value=attendance)
    monkeypatch.setattr(insights_sc, "get_user", get_user)
    monkeypatch.setattr(insights_sc, "get_attendance_stats", get_attendance_stats)
    return get_user, get_attendance_stats


def test_post_student_insights_returns_success_when_integrations_succeed(
    client_and_db, monkeypatch
):
    client, _ = client_and_db
    _mock_integrations(monkeypatch, profile_success=True, attendance_success=True)

    response = client.post(
        "/students/insights", json=_student_payload(), headers=_headers()
    )

    assert response.status_code == 201
    assert response.json()["student"]["student_id"] == 7
    assert response.json()["profile"]["success"] is True
    assert response.json()["attendance"]["success"] is True
    assert response.json()["status"] == "success"
    assert response.json()["failed_services"] == []


def test_post_student_insights_rejects_invalid_jwt(client_and_db):
    client, db = client_and_db

    response = client.post(
        "/students/insights",
        json=_student_payload(),
        headers=_headers("invalid-token"),
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    db.scalars.assert_not_called()


@pytest.mark.parametrize(
    ("profile_success", "attendance_success", "failed_services"),
    [
        (False, True, ["profile"]),
        (True, False, ["attendance"]),
    ],
)
def test_post_student_insights_reports_one_integration_failure(
    client_and_db,
    monkeypatch,
    profile_success,
    attendance_success,
    failed_services,
):
    client, _ = client_and_db
    _mock_integrations(
        monkeypatch,
        profile_success=profile_success,
        attendance_success=attendance_success,
    )

    response = client.post(
        "/students/insights", json=_student_payload(), headers=_headers()
    )

    assert response.status_code == 201
    assert response.json()["status"] == "partial"
    assert response.json()["failed_services"] == failed_services


def test_post_student_insights_reports_both_integrations_failing(
    client_and_db, monkeypatch
):
    client, _ = client_and_db
    _mock_integrations(monkeypatch, profile_success=False, attendance_success=False)

    response = client.post(
        "/students/insights", json=_student_payload(), headers=_headers()
    )

    assert response.status_code == 201
    assert response.json()["status"] == "failed"
    assert response.json()["failed_services"] == ["profile", "attendance"]


def test_post_student_insights_rejects_duplicate_student_email(
    client_and_db, monkeypatch
):
    client, db = client_and_db
    db.commit.side_effect = IntegrityError("insert student", {}, _UniqueViolation())
    get_user, get_attendance_stats = _mock_integrations(
        monkeypatch, profile_success=True, attendance_success=True
    )

    response = client.post(
        "/students/insights", json=_student_payload(), headers=_headers()
    )

    assert response.status_code == 409
    assert (
        response.json()["error"]["message"]
        == "A student with this email already exists"
    )
    db.rollback.assert_called_once()
    get_user.assert_not_awaited()
    get_attendance_stats.assert_not_awaited()
