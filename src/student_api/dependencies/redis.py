from fastapi import Request
from redis.asyncio import Redis


def get_redis_client(req: Request) -> Redis:
    redis_client = req.app.state.redis_client
    return redis_client
