from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")
    email: str
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(extra="ignore", from_attributes=True)
    user_id: int
    email: str
    password_hash: str
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
