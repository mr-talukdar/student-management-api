from student_api.db.session import session_maker
from student_api.models.students import Student
from student_api.schemas import StudentResponse

from sqlalchemy import select


# with session_maker() as session:
#     new_student = Student(
#         name="Rahul", email="rahul2@example.com", age=25, department="maths"
#     )

#     session.add(new_student)
#     session.commit()


with session_maker() as session:
    stmt = select(Student).where(Student.name == "Rahul")
    students = session.scalars(stmt).all()
    if students is not None:
        response: list[StudentResponse] = [
            StudentResponse.model_validate(student) for student in students
        ]
        print(response)
