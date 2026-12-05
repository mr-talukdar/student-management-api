from typing import Literal

from pydantic import BaseModel

from student_api.schemas.integrations import IntegrationResponse
from student_api.schemas.students import StudentResponse


class InsightsResponse(BaseModel):
    student: StudentResponse | None = None
    profile: IntegrationResponse | None = None
    attendance: IntegrationResponse | None = None
    status: Literal["success", "partial", "failed"] = "failed"
    failed_services: list[str] = []
