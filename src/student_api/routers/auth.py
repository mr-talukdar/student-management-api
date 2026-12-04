from fastapi import APIRouter, Depends
from fastapi.exceptions import HTTPException
from sqlalchemy.orm import Session

from student_api.db.session import get_db
from student_api.schemas.auth import LoginRequest, OAuth2Response
from student_api.schemas.users import UserCreate, UserResponse
from student_api.services.auth_service import login_user
from student_api.services.user_creation import ExistingUserException, create_user

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=201)
def create_new_user_route(user: UserCreate, db: Session = Depends(get_db)):  # noqa: B008
    try:
        new_user = create_user(db, user)
        return new_user
    except ExistingUserException as exc:
        raise HTTPException(status_code=409, detail="User Already exists") from exc


@router.post("/login", response_model=OAuth2Response, status_code=200)
def user_login(login_details: LoginRequest, db: Session = Depends(get_db)):  # noqa: B008
    token = login_user(login_details, db)
    return OAuth2Response(access_token=token)
