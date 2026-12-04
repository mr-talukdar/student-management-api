from fastapi import Depends
from fastapi.exceptions import HTTPException
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.orm import Session

from student_api.auth.token_security import decode_access_token
from student_api.db.session import get_db
from student_api.models.users import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),  # noqa: B008
) -> User:
    try:
        claims = decode_access_token(token)
        user_id = int(claims.claims.sub)
    except (InvalidTokenError, ValueError) as exc:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    stmt = select(User).where(User.user_id == user_id)
    user = db.scalars(stmt).first()
    if user is None or user.is_active is False:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_role(role: str):
    def role_checker(user: User = Depends(get_current_user)) -> User:  # noqa: B008
        if user.role.lower() == role.lower():
            return user
        else:
            raise HTTPException(status_code=403, detail="Insufficient permissions")

    return role_checker
