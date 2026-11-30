import logging
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse

from student_api.schemas import StudentCreate, StudentResponse

app = FastAPI()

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


@app.get("/students/zero")
async def zerodivisiontest():
    return 10 / 0


students = {
    1: {
        "name": "Rahul",
        "email": "rahul@example.com",
        "age": 26,
        "department": "Engineering",
    },
    2: {
        "name": "Amit",
        "email": "amit@example.com",
        "age": 24,
        "department": "Science",
    },
    3: {
        "name": "Priya",
        "email": "priya@example.com",
        "age": 22,
        "department": "Mathematics",
    },
    4: {
        "name": "Sneha",
        "email": "sneha@example.com",
        "age": 23,
        "department": "Engineering",
    },
}


@app.get("/")
async def root():
    return {"message": "Student Management API is running", "version": "0.1.0"}


@app.get("/students/{student_id}")
async def get_student(student_id: int):

    if not student_id in students:
        raise HTTPException(status_code=404, detail="Item not found")
    return students[student_id]


@app.get("/students")
async def list_students(
    department: str | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return {"department": department, "limit": limit, "offset": offset}


@app.post("/students", response_model=StudentResponse)
async def create_student(student: StudentCreate, response: Response):

    email = str(student.email).lower().strip()
    emails_existing = {stu["email"] for stu in students.values()}
    if email in emails_existing:
        raise HTTPException(
            status_code=409,
            detail="An student with the email already exists",
        )

    student_id = uuid4()
    timestamp = datetime.now(UTC)
    response.status_code = 201
    return {
        "student_id": student_id,
        "cow": "white",
        "created_at": timestamp,
        **student.model_dump(),
    }
