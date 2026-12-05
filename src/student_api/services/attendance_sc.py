import httpx

from student_api.schemas.integrations import AcResult, Error, IntegrationResponse


async def get_attendance_stats(
    client: httpx.AsyncClient, user_id: int
) -> IntegrationResponse:
    try:
        response = await client.get(f"/users/{user_id}/todos")
        response.raise_for_status()
        data = response.json()
        if data is None or len(data) == 0:
            return IntegrationResponse(
                success=True,
                data=(
                    AcResult(
                        total_tasks=0, completed=0, pending=0, completion_percentage=0
                    ).model_dump()
                ),
            )
        total_tasks = len(data)
        completed = len([data_point for data_point in data if data_point["completed"]])
        pending = total_tasks - completed
        completion_percentage = (completed / total_tasks) * 100
        result = AcResult(
            total_tasks=total_tasks,
            completed=completed,
            pending=pending,
            completion_percentage=completion_percentage,
        )
        return IntegrationResponse(success=True, data=result.model_dump())
    except httpx.TimeoutException:
        return IntegrationResponse(
            success=False,
            error=Error(code=str(504), message="The request Get User Timed Out"),
        )
    except httpx.HTTPStatusError as exc:
        return IntegrationResponse(
            success=False,
            error=Error(
                code=str(exc.response.status_code),
                message="Error getting the resource",
            ),
        )
