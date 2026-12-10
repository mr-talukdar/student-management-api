from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from redis.exceptions import RedisError

from student_api.client.jsonplaceholder import create_http_client
from student_api.core.redis_client import create_redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    limits = httpx.Limits(
        max_connections=50,
        max_keepalive_connections=20,
    )
    async with (
        create_http_client(limits=limits, timeout=10) as client,
        create_redis_client() as redis_client,
    ):
        try:
            ping_result = await redis_client.ping()
            print(f"Redis status is {ping_result}")
        except RedisError as exc:
            raise RuntimeError("Cannot start redis, application start aborted") from exc
        app.state.http_client = client
        app.state.redis_client = redis_client
        yield
    print("redis is closing, lifecycle is done")
