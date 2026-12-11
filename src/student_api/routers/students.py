import asyncio
import json
import logging
import time
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy import func, select
from starlette.concurrency import run_in_threadpool

from student_api.auth.dependencies import get_current_user, require_role
from student_api.db.session import get_db
from student_api.dependencies.redis import get_redis_client
from student_api.models.students import Student
from student_api.schemas.students import (
    StudentCreate,
    StudentListResponse,
    StudentResponse,
)
from student_api.services.student_creation import (
    ExistingStudentException,
    create_student,
)

router = APIRouter()
logger = logging.getLogger(__name__)

CACHE_TTL_SECONDS = 300
LOCK_TTL_SECONDS = 10
LOCK_WAIT_TIMEOUT_SECONDS = 10
LOCK_POLL_INTERVAL_SECONDS = 0.1
RELEASE_LOCK_SCRIPT = """
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
end
return 0
"""


@router.get("/students/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: int,
    db=Depends(get_db),  # noqa: B008
    user=Depends(get_current_user),  # noqa: B008
):
    stmt = select(Student).where(Student.student_id == student_id)

    student = db.scalars(stmt).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return StudentResponse.model_validate(student)


@router.get("/students", response_model=StudentListResponse)
async def list_students(
    department: str | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db=Depends(get_db),  # noqa: B008
    user=Depends(get_current_user),  # noqa: B008
    redis: Redis = Depends(get_redis_client),  # noqa: B008
):
    key = f"student:{department}:{limit}:{offset}"
    lock_key = f"lock:{key}"
    lock_uuid = str(uuid4())
    lock_acquired = False

    def _get_students() -> StudentListResponse:
        stmt = select(Student)
        count_stmt = select(func.count()).select_from(Student)
        if department is not None:
            stmt = stmt.where(Student.department == department)
            count_stmt = count_stmt.where(Student.department == department)

        stmt = stmt.limit(limit).offset(offset)

        students = db.scalars(stmt).all()
        total = db.scalar(count_stmt)
        return StudentListResponse(
            total=total,
            items=[StudentResponse.model_validate(student) for student in students],
            limit=limit,
            offset=offset,
        )

    try:
        cached_response = None
        try:
            student_cache = await redis.get(key)
            if student_cache is not None:
                cached_response = json.loads(student_cache)
            else:
                deadline = time.monotonic() + LOCK_WAIT_TIMEOUT_SECONDS
                while time.monotonic() < deadline:
                    lock_acquired = bool(
                        await redis.set(
                            lock_key, lock_uuid, nx=True, ex=LOCK_TTL_SECONDS
                        )
                    )
                    if lock_acquired:
                        # Another request may have populated the cache before we got the lock.
                        student_cache = await redis.get(key)
                        if student_cache is not None:
                            cached_response = json.loads(student_cache)
                        break

                    await asyncio.sleep(LOCK_POLL_INTERVAL_SECONDS)
                    student_cache = await redis.get(key)
                    if student_cache is not None:
                        cached_response = json.loads(student_cache)
                        break
        except RedisError as exc:
            logger.warning("Redis error while loading student cache: %s", exc)

        if cached_response is not None:
            return cached_response

        response = await run_in_threadpool(_get_students)
        if lock_acquired:
            try:
                await redis.set(key, response.model_dump_json(), ex=CACHE_TTL_SECONDS)
            except RedisError as exc:
                logger.warning("Unable to cache student list: %s", exc)
        return response
    finally:
        if lock_acquired:
            try:
                await redis.eval(RELEASE_LOCK_SCRIPT, 1, lock_key, lock_uuid)
            except RedisError as exc:
                logger.warning("Unable to release student cache lock: %s", exc)


@router.post("/students", response_model=StudentResponse, status_code=201)
async def create_student_route(
    student: StudentCreate,
    db=Depends(get_db),  # noqa: B008
    user=Depends(require_role("admin")),  # noqa: B008
    redis=Depends(get_redis_client),  # noqa: B008
):
    try:
        return await create_student(db, student, redis)
    except ExistingStudentException as exc:
        raise HTTPException(
            status_code=409,
            detail="A student with this email already exists",
        ) from exc
