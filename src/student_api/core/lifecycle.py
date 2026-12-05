from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from student_api.client.jsonplaceholder import create_http_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    limits = httpx.Limits(
        max_connections=50,
        max_keepalive_connections=20,
    )
    async with create_http_client(limits=limits, timeout=10) as client:
        app.state.http_client = client
        yield
