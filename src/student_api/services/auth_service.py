from fastapi.exceptions import HTTPException
from pwdlib.exceptions import HashVerificationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from student_api.auth.password_security import verify_update_pw
from student_api.auth.token_security import create_access_token
from student_api.models.users import User
from student_api.schemas.auth import LoginRequest


def login_user(user: LoginRequest, db: Session) -> str:
    try:
        email = user.email.strip().lower()
        stmt = select(User).where(User.email == email)
        db_user = db.scalar(stmt)
        if db_user is None:
            raise HTTPException(status_code=401, detail="Failed to Verify the user")
        if db_user.is_active is False:
            raise HTTPException(status_code=401, detail="Failed to Verify the user")
        verification_object = verify_update_pw(user.password, db_user.password_hash)
        user_id = db_user.user_id
        if verification_object.new_hash is not None:
            db_user.password_hash = verification_object.new_hash
            db.commit()
        token = create_access_token(user_id)
        return token
    except HashVerificationError as exc:
        raise HTTPException(
            status_code=401, detail="Failed to Verify the user"
        ) from exc
