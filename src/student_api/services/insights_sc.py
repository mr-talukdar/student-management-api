import asyncio
from typing import Literal

from httpx import AsyncClient
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from student_api.schemas.insights import InsightsResponse
from student_api.schemas.students import StudentCreate, StudentResponse
from student_api.services.academic_sc import get_user
from student_api.services.attendance_sc import get_attendance_stats
from student_api.services.student_creation import create_student


async def get_insights(
    db: Session, student_detail: StudentCreate, client: AsyncClient
) -> InsightsResponse:

    student: StudentResponse = await run_in_threadpool(
        create_student, db, student_detail
    )
    student_id = student.student_id
    profile, attendance = await asyncio.gather(
        get_user(client, student_id), get_attendance_stats(client, student_id)
    )
    failed_services = [
        name
        for name, result in [
            ("profile", profile),
            ("attendance", attendance),
        ]
        if not result.success
    ]


    if not failed_services:
        status: Literal["success", "partial", "failed"] = "success"
    elif len(failed_services) == 1:
        status = "partial"
    else:
        status = "failed"

    return InsightsResponse(
        student=student,
        profile=profile,
        attendance=attendance,
        failed_services=failed_services,
        status=status,
    )
