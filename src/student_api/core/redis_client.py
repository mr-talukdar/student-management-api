from redis.asyncio import Redis

from student_api.core.config import settings


def create_redis_client() -> Redis:
    r = Redis.from_url(settings.REDIS_URL, decode_responses=True, max_connections=10)
    return r
