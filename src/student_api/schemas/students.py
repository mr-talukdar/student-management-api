from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StudentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")  # type: ignore
    name: str
    email: EmailStr
    age: int = Field(ge=0, le=100)
    department: str


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    student_id: int
    name: str
    email: EmailStr
    age: int = Field(ge=0, le=100)
    department: str
    created_at: datetime


class StudentListResponse(BaseModel):
    total: int
    items: list[StudentResponse]
    limit: int
    offset: int
