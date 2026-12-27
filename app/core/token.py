"""- security.py handles password hashing and verification.
- token.py handles JWT creation and later token decoding.
- config.py stores application settings."""

"""
JWT Token Management

Responsible for generating and decoding JWT access tokens
used for user authentication.
"""

from datetime import UTC, datetime, timedelta

import jwt

from app.core.config import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    JWT_ALGORITHM,
    JWT_SECRET_KEY,
)


def create_access_token(user_id: int) -> str:
    """generates an access token for a user after successful login.
    Where does user_id come from?
    It comes from the users table in PostgreSQL."""

    # Get the current UTC time.
    now = datetime.now(UTC)
    # Define the token payload (claims).
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }

    # Sign the payload and generate the JWT.
    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

    return token


def decode_access_token(token: str) -> dict:
    """Decode and verify a JWT access token."""

    payload = jwt.decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM],
    )

    return payload
