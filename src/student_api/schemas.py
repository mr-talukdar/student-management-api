from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class StudentCreate(BaseModel):
    name: str
    email: EmailStr
    age: int = Field(ge=0, le=100)
    department: str


class StudentResponse(BaseModel):
    student_id: UUID
    name: str
    email: EmailStr
    age: int = Field(ge=0, le=100)
    department: str
    created_at: datetime
