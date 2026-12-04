from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from student_api.models.students import Student
from student_api.schemas.students import StudentCreate, StudentResponse


class ExistingStudentException(Exception):
    pass


def create_student(db: Session, student: StudentCreate) -> StudentResponse:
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
