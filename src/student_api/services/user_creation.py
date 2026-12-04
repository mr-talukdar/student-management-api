from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from student_api.auth.password_security import hash_pw
from student_api.models.users import User
from student_api.schemas.users import UserCreate, UserResponse


class ExistingUserException(Exception):
    pass


def create_user(
    db: Session,
    user: UserCreate,
) -> UserResponse:
    try:
        db_user = User(
            email=user.email.strip().lower(),
            password_hash=hash_pw(user.password),
            role="student",
            is_active=True,
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return UserResponse.model_validate(db_user)
    except IntegrityError as exc:
        db.rollback()
        pg_code = getattr(exc.orig, "sqlstate", None)

        if pg_code == "23505":
            raise ExistingUserException from exc
        raise
