"""
API Dependencies

Provides reusable dependencies for authentication
and database access across API endpoints.
"""

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.token import decode_access_token
from app.db.session import get_db
from app.models.user import User

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),  # noqa: B008
    db: Session = Depends(get_db),  # noqa: B008
) -> User:
    """Validate the JWT and return the authenticated user."""

    # Extract the JWT from the Authorization header.
    token = credentials.credentials

    # Decode and verify the JWT.
    try:
        payload = decode_access_token(token)
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract the user ID from the JWT subject claim.
    user_id = payload.get("sub")

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Convert the user ID from string to integer.
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Find the authenticated user in PostgreSQL.
    statement = select(User).where(User.id == user_id)
    user = db.scalar(statement)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


"""1. Extract token: Gets the JWT from the HTTP Authorization header using HTTPBearer.
2. Decode token: Verifies the JWT signature and expiration.
3. Extract user ID: Reads the sub claim from the JWT payload.
4. Validate user ID: Checks that sub exists and converts it into an integer.
5. Database lookup: Searches PostgreSQL for the corresponding user.
6. Return user: Returns the actual SQLAlchemy User object if found.
7. Reject invalid requests: Raises HTTP 401 if the user cannot be authenticated."""
