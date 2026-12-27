"""
Authentication Service

Handles user registration and login business logic,
including duplicate checks and password verification.
"""

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.core.token import create_access_token
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin


def register_user(db: Session, user_data: UserCreate) -> User:
    """Register a new user."""

    # Check whether the email is already registered.
    email_statement = select(User).where(User.email == user_data.email)
    existing_email = db.scalar(email_statement)

    if existing_email:
        raise HTTPException(
            status_code=409,
            detail="Email already registered",
        )

    # Check whether the phone number is already registered.
    phone_statement = select(User).where(User.phone_number == user_data.phone_number)
    existing_phone = db.scalar(phone_statement)

    if existing_phone:
        raise HTTPException(
            status_code=409,
            detail="Phone number already registered",
        )

    # Hash the plain password before storing it in the database.
    hashed_password = hash_password(user_data.password)

    # Create a new SQLAlchemy User object.
    new_user = User(
        email=user_data.email,
        phone_number=user_data.phone_number,
        hashed_password=hashed_password,
    )

    # Save the user and handle database integrity violations.
    try:
        db.add(new_user)  # Add the new user to the database session.
        db.commit()  # Attempt to permanently save the user.
        db.refresh(new_user)  # Reload database-generated values, such as the ID.

    except IntegrityError as exc:
        # Undo the failed transaction and reset the database session.
        db.rollback()

        # Get the original database-driver error and normalise its case.
        error_message = str(exc.orig).lower()

        # Identify whether the database rejected a duplicate email.
        if "email" in error_message:
            raise HTTPException(
                status_code=409,
                detail="Email already registered",
            ) from exc

        # Identify whether the database rejected a duplicate phone number.
        if "phone_number" in error_message:
            raise HTTPException(
                status_code=409,
                detail="Phone number already registered",
            ) from exc

        # Re-raise unexpected integrity errors instead of misreporting them.
        raise

    # Return the registered user object to the API endpoint.
    return new_user


def login_user(db: Session, user_data: UserLogin) -> dict:
    """Authenticate a user and generate an access token."""

    # Find the user by email.
    statement = select(User).where(User.email == user_data.email)
    user = db.scalar(statement)

    # Reject invalid email or password.
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate JWT access token for the authenticated user.
    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }
