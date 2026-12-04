from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select

from student_api.auth.dependencies import get_current_user, require_role
from student_api.db.session import get_db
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
def list_students(
    department: str | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db=Depends(get_db),  # noqa: B008
    user=Depends(get_current_user),  # noqa: B008
):
    stmt = select(Student)
    count_stmt = select(func.count()).select_from(Student)
    if department is not None:
        stmt = stmt.where(Student.department == department)
        count_stmt = count_stmt.where(Student.department == department)

    stmt = stmt.limit(limit).offset(offset)

    students = db.scalars(stmt).all()
    total = db.scalar(count_stmt)
    response: list[StudentResponse] = [
        StudentResponse.model_validate(student) for student in students
    ]
    return {
        "total": total,
        "items": response,
        "limit": limit,
        "offset": offset,
    }


@router.post("/students", response_model=StudentResponse, status_code=201)
def create_student_route(
    student: StudentCreate,
    db=Depends(get_db),  # noqa: B008
    user=Depends(require_role("admin")),  # noqa: B008
):
    try:
        return create_student(db, student)
    except ExistingStudentException as exc:
        raise HTTPException(
            status_code=409,
            detail="A student with this email already exists",
        ) from exc
