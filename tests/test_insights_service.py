import asyncio
from datetime import datetime
from unittest.mock import AsyncMock, Mock

import pytest
from httpx import AsyncClient
from sqlalchemy.orm import Session

from student_api.schemas.integrations import IntegrationResponse
from student_api.schemas.students import StudentCreate, StudentResponse
from student_api.services import insights_sc


@pytest.mark.parametrize(
    ("profile_success", "attendance_success", "expected_status", "failed_services"),
    [
        (True, True, "success", []),
        (False, True, "partial", ["profile"]),
        (True, False, "partial", ["attendance"]),
        (False, False, "failed", ["profile", "attendance"]),
    ],
)
def test_get_insights_reports_integration_status(
    monkeypatch,
    profile_success,
    attendance_success,
    expected_status,
    failed_services,
):
    db = Mock(spec=Session)
    student_detail = StudentCreate(
        name="Ada Lovelace",
        email="ada@example.com",
        age=20,
        department="Engineering",
    )
    student = StudentResponse(
        student_id=7,
        name="Ada Lovelace",
        email="ada@example.com",
        age=20,
        department="Engineering",
        created_at=datetime(2026, 1, 1),
    )
    profile = IntegrationResponse(success=profile_success)
    attendance = IntegrationResponse(success=attendance_success)
    create_student_mock = AsyncMock(return_value=student)
    get_user_mock = AsyncMock(return_value=profile)
    get_attendance_stats_mock = AsyncMock(return_value=attendance)

    monkeypatch.setattr(insights_sc, "create_student", create_student_mock)
    monkeypatch.setattr(insights_sc, "get_user", get_user_mock)
    monkeypatch.setattr(insights_sc, "get_attendance_stats", get_attendance_stats_mock)

    async def invoke():
        async with AsyncClient() as client:
            result = await insights_sc.get_insights(db, student_detail, client)
            return client, result

    client, result = asyncio.run(invoke())

    assert result.student == student
    assert result.profile == profile
    assert result.attendance == attendance
    assert result.status == expected_status
    assert result.failed_services == failed_services
    create_student_mock.assert_awaited_once_with(db, student_detail)
    get_user_mock.assert_awaited_once_with(client, student.student_id)
    get_attendance_stats_mock.assert_awaited_once_with(client, student.student_id)
