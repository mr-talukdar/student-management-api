from httpx import AsyncClient, HTTPStatusError, TimeoutException

from student_api.schemas.integrations import Error, IntegrationResponse


async def get_user(client: AsyncClient, user_id: int) -> IntegrationResponse:

    try:
        data = await client.get(f"/users/{user_id}")
        data.raise_for_status()
        return IntegrationResponse(success=True, data=data.json())
    except TimeoutException:
        return IntegrationResponse(
            success=False,
            error=Error(code=str(504), message="The request Get User Timed Out"),
        )
    except HTTPStatusError as exc:
        return IntegrationResponse(
            success=False,
            error=Error(
                code=str(exc.response.status_code),
                message="Error getting the resource",
            ),
        )
