from fastapi import Request
from httpx import AsyncClient


def get_http_client(req: Request) -> AsyncClient:
    client = req.app.state.http_client
    return client
