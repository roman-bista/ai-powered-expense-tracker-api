"""
Authentication Service

Handles user registration and login business logic,
including duplicate checks and password verification.
"""

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import User
from app.schemas.user import UserCreate


def register_user(db: Session, user_data: UserCreate) -> User:
    """Register a new user."""

    # Check for an existing email.
    email_statement = select(User).where(User.email == user_data.email)
    existing_email = db.scalar(email_statement)

    if existing_email:
        raise HTTPException(
            status_code=409,
            detail="Email already registered",
        )

    # Check for an existing phone number.
    phone_statement = select(User).where(User.phone_number == user_data.phone_number)
    existing_phone = db.scalar(phone_statement)

    if existing_phone:
        raise HTTPException(
            status_code=409,
            detail="Phone number already registered",
        )

    # Hash the password before storing it.
    hashed_password = hash_password(user_data.password)

    # Create the database user object.
    new_user = User(
        email=user_data.email,
        phone_number=user_data.phone_number,
        hashed_password=hashed_password,
    )

    # Save the user to the database.
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user
