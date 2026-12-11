from logging import Logger
from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from student_api.models.students import Student
from student_api.schemas.students import StudentCreate, StudentResponse


class ExistingStudentException(Exception):
    pass


async def create_student(
    db: Session, student: StudentCreate, redis: Redis | None = None
) -> StudentResponse:
    def _insert_student() -> StudentResponse:
        try:
            db_student = Student(
                name=student.name,
                email=str(student.email).lower().strip(),
                age=student.age,
                department=student.department,
            )
            db.add(db_student)
            db.commit()
            db.refresh(db_student)

            return StudentResponse.model_validate(db_student)
        except IntegrityError as exc:
            db.rollback()
            pg_code = getattr(exc.orig, "sqlstate", None)

            if pg_code == "23505":
                raise ExistingStudentException from exc
            raise

    created_student = await run_in_threadpool(_insert_student)
    try:
        if redis is not None:
            keys = [key async for key in redis.scan_iter(match="student:*", count=100)]
            if keys:
                await redis.delete(*keys)
    except RedisError as exc:
        print(exc)
    return created_student
