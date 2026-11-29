from datetime import datetime
from fastapi import FastAPI, Query, Response
from uuid import uuid4
from student_api.schemas import StudentCreate, StudentResponse

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Student Management API is running", "version": "0.0.1"}


@app.get("/students/{student_id}")
async def get_student(student_id: int):
    return {"student_id": student_id}


@app.get("/students")
async def list_students(
    department: str | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return {"department": department, "limit": limit, "offset": offset}


@app.post("/students", response_model=StudentResponse)
async def create_student(student: StudentCreate, response: Response):
    student_id = uuid4()
    timestamp = datetime.now()
    response.status_code = 201
    return {"student_id": student_id, "created_at": timestamp, **student.model_dump()}
