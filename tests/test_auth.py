import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from student_api.auth.token_security import create_access_token, decode_access_token
from student_api.core.config import settings


def _create_token(
    signing_secret: str | None = None, **claim_overrides: str | float
) -> str:
    now = datetime.now(UTC)
    payload: dict[str, str | float] = {
        "sub": "40089696",
        "iat": now.timestamp(),
        "exp": (
            now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        ).timestamp(),
        "jti": str(uuid.uuid4()),
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE,
    }
    payload.update(claim_overrides)
    return jwt.encode(
        payload,
        signing_secret or settings.SIGNING_SECRET,
        settings.JWT_ALGORITHM,
    )


def test_create_decode():
    token = create_access_token("40089696")

    decoded = decode_access_token(token)

    assert decoded is not None
    assert decoded.claims.sub == "40089696"


def test_reject_token_signed_with_different_secret():
    token = _create_token(
        signing_secret="a-different-signing-secret-long-enough-for-hmac"
    )

    with pytest.raises(jwt.exceptions.InvalidTokenError):
        decode_access_token(token)


def test_reject_expired_token():
    token = _create_token(exp=(datetime.now(UTC) - timedelta(minutes=1)).timestamp())

    with pytest.raises(jwt.exceptions.InvalidTokenError):
        decode_access_token(token)


def test_reject_incorrect_issuer():
    token = _create_token(iss="incorrect-issuer")

    with pytest.raises(jwt.exceptions.InvalidTokenError):
        decode_access_token(token)


def test_reject_incorrect_audience():
    token = _create_token(aud="incorrect-audience")

    with pytest.raises(jwt.exceptions.InvalidTokenError):
        decode_access_token(token)


def test_reject_malformed_token():
    with pytest.raises(jwt.exceptions.InvalidTokenError):
        decode_access_token("not-a-jwt")


def test_reject_token_missing_required_claim():
    now = datetime.now(UTC)
    token = jwt.encode(
        {
            "sub": "40089696",
            "iat": now.timestamp(),
            "exp": (
                now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
            ).timestamp(),
            "iss": settings.JWT_ISSUER,
            "aud": settings.JWT_AUDIENCE,
        },
        settings.SIGNING_SECRET,
        settings.JWT_ALGORITHM,
    )

    with pytest.raises(jwt.exceptions.InvalidTokenError):
        decode_access_token(token)
