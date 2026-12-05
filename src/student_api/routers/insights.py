from fastapi import Depends, HTTPException
from fastapi.routing import APIRouter
from httpx import AsyncClient
from sqlalchemy.orm import Session

from student_api.auth.dependencies import get_current_user
from student_api.db.session import get_db
from student_api.dependencies.http import get_http_client
from student_api.models.users import User
from student_api.schemas.insights import InsightsResponse
from student_api.schemas.students import StudentCreate
from student_api.services.insights_sc import get_insights
from student_api.services.student_creation import ExistingStudentException

router = APIRouter()


@router.post("/students/insights", response_model=InsightsResponse, status_code=201)
async def get_insights_route(
    student: StudentCreate,
    db: Session = Depends(get_db),  # noqa: B008
    user: User = Depends(get_current_user),  # noqa: B008
    http_client: AsyncClient = Depends(get_http_client),  # noqa: B008
):

    try:
        return await get_insights(db, student, http_client)
    except ExistingStudentException as exc:
        raise HTTPException(
            status_code=409,
            detail="A student with this email already exists",
        ) from exc
