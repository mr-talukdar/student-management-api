import uuid
from datetime import UTC, datetime, timedelta

import jwt
from pydantic import ValidationError

from student_api.core.config import settings
from student_api.schemas.auth import jwt_decoded, jwt_payload


def create_access_token(id_user: int) -> str:
    payload = {
        "sub": str(id_user),
        "iat": datetime.now(UTC).timestamp(),
        "exp": (
            datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        ).timestamp(),
        "jti": str(uuid.uuid4()),
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
    }
    token = jwt.encode(payload, settings.SIGNING_SECRET, settings.JWT_ALGORITHM)
    return token


def decode_access_token(token: str) -> jwt_decoded:
    try:
        claims = jwt_payload.model_validate(
            jwt.decode(
                token,
                settings.SIGNING_SECRET,
                algorithms=[settings.JWT_ALGORITHM],
                audience=settings.JWT_AUDIENCE,
                issuer=settings.JWT_ISSUER,
                options={"require": ["sub", "iat", "exp", "jti", "iss", "aud"]},
            )
        )
        return jwt_decoded.model_validate({"claims": claims})
    except (ValidationError, jwt.exceptions.InvalidTokenError) as exc:
        raise jwt.exceptions.InvalidTokenError("Invalid token") from exc
