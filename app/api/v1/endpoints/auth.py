"""Authentication API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserRegistrationResponse,
    TokenResponse,
)
from app.services.auth_service import login_user, register_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRegistrationResponse, status_code=201)
def register(user_data: UserCreate, db: Session = Depends(get_db)):  # noqa: B008
    """Register a new user and return a success message."""

    user = register_user(db, user_data)

    return {
        "message": "User registered successfully",
        "user": user,
    }


@router.post("/login", response_model=TokenResponse)
def login(user_data: UserLogin, db: Session = Depends(get_db)):  # noqa: B008
    """Authenticate a user and return a JWT access token."""

    return login_user(db, user_data)
