import asyncio
from unittest.mock import AsyncMock, Mock

import httpx

from student_api.services.academic_sc import get_user
from student_api.services.attendance_sc import get_attendance_stats


def _response(status_code: int, json_data):
    request = httpx.Request("GET", "https://jsonplaceholder.typicode.com/test")
    return httpx.Response(status_code, json=json_data, request=request)


def test_get_user_returns_user_data():
    client = Mock()
    client.get = AsyncMock(return_value=_response(200, {"id": 7, "name": "Ada"}))

    result = asyncio.run(get_user(client, 7))

    assert result.success is True
    assert result.data == {"id": 7, "name": "Ada"}
    assert result.error is None
    client.get.assert_awaited_once_with("/users/7")


def test_get_user_returns_timeout_error():
    client = Mock()
    client.get = AsyncMock(side_effect=httpx.TimeoutException("request timed out"))

    result = asyncio.run(get_user(client, 7))

    assert result.success is False
    assert result.data is None
    assert result.error is not None
    assert result.error.code == "504"
    assert result.error.message == "The request Get User Timed Out"


def test_get_user_returns_http_status_error():
    client = Mock()
    client.get = AsyncMock(return_value=_response(404, {"message": "Not found"}))

    result = asyncio.run(get_user(client, 7))

    assert result.success is False
    assert result.data is None
    assert result.error is not None
    assert result.error.code == "404"
    assert result.error.message == "Error getting the resource"


def test_get_attendance_stats_calculates_totals():
    client = Mock()
    client.get = AsyncMock(
        return_value=_response(
            200,
            [
                {"id": 1, "completed": True},
                {"id": 2, "completed": False},
                {"id": 3, "completed": True},
                {"id": 4, "completed": False},
            ],
        )
    )

    result = asyncio.run(get_attendance_stats(client, 7))

    assert result.success is True
    assert result.data == {
        "total_tasks": 4,
        "completed": 2,
        "pending": 2,
        "completion_percentage": 50.0,
    }
    assert result.error is None
    client.get.assert_awaited_once_with("/users/7/todos")


def test_get_attendance_stats_handles_empty_data():
    client = Mock()
    client.get = AsyncMock(return_value=_response(200, []))

    result = asyncio.run(get_attendance_stats(client, 7))

    assert result.success is True
    assert result.data == {
        "total_tasks": 0,
        "completed": 0,
        "pending": 0,
        "completion_percentage": 0,
    }


def test_get_attendance_stats_returns_timeout_error():
    client = Mock()
    client.get = AsyncMock(side_effect=httpx.TimeoutException("request timed out"))

    result = asyncio.run(get_attendance_stats(client, 7))

    assert result.success is False
    assert result.data is None
    assert result.error is not None
    assert result.error.code == "504"
    assert result.error.message == "The request Get User Timed Out"


def test_get_attendance_stats_returns_http_status_error():
    client = Mock()
    client.get = AsyncMock(return_value=_response(503, {"message": "Unavailable"}))

    result = asyncio.run(get_attendance_stats(client, 7))

    assert result.success is False
    assert result.data is None
    assert result.error is not None
    assert result.error.code == "503"
    assert result.error.message == "Error getting the resource"
