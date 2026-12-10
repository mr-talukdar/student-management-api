from unittest.mock import AsyncMock, MagicMock, patch

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from redis.asyncio import Redis

from student_api.dependencies.redis import get_redis_client
from student_api.main import app


def test_get_redis_client_returns_app_state_client():
    app = FastAPI()
    redis_client = MagicMock(spec=Redis)
    app.state.redis_client = redis_client
    request = Request({"type": "http", "app": app})

    assert get_redis_client(request) is redis_client


def test_lifespan_registers_redis_client():
    redis_client = MagicMock(spec=Redis)
    redis_client.ping = AsyncMock()
    redis_context = MagicMock()
    redis_context.__aenter__ = AsyncMock(return_value=redis_client)
    redis_context.__aexit__ = AsyncMock(return_value=False)

    with (
        patch(
            "student_api.core.lifecycle.create_redis_client",
            return_value=redis_context,
        ),
        TestClient(app),
    ):
        assert app.state.redis_client is redis_client

    redis_client.ping.assert_awaited_once()
