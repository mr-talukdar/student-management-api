from typing import Any

from pydantic import BaseModel


class Error(BaseModel):
    code: str
    message: str


class IntegrationResponse(BaseModel):
    success: bool
    data: dict[str, Any] | None = None
    error: Error | None = None


class AcResult(BaseModel):
    total_tasks: int
    completed: int
    pending: int
    completion_percentage: float
