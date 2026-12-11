import logging

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from redis import Redis

from student_api.core.lifecycle import lifespan
from student_api.dependencies.redis import get_redis_client
from student_api.routers import auth, insights, students

app = FastAPI(lifespan=lifespan)

logger = logging.getLogger(__name__)


@app.exception_handler(HTTPException)
async def HTTPExceptionhandler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {"code": exc.detail, "message": exc.detail},
        },
        headers=exc.headers,
    )


@app.exception_handler(Exception)
async def generic_handler(request: Request, exc: Exception):

    logger.exception("Unhandled application exception")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An internal server error occurred",
            },
        },
    )


@app.get("/")
async def root(redis: Redis = Depends(get_redis_client)):  # noqa: B008
    redis_up = await redis.ping()  # type: ignore

    return {
        "message": "Student Management API is running",
        "version": "0.1.0",
        "Redis": redis_up,
    }


app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(students.router, tags=["Students"])
app.include_router(insights.router, tags=["Insights"])
