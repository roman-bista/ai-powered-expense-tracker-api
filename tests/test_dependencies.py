"""
Authentication Dependency Tests

Tests JWT validation and authenticated user retrieval.
"""

from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.api.dependencies import get_current_user
from app.core.config import JWT_ALGORITHM, JWT_SECRET_KEY
from app.core.security import hash_password
from app.core.token import create_access_token
from app.models.user import User


def test_get_current_user_returns_user(
    test_db,
):  # testdb is a pytest fixture/Pytest automatically provides the SQLite database session.
    """Test that a valid JWT returns the existing user."""

    user = User(
        email="roman@example.com",
        phone_number="9800000000",
        hashed_password=hash_password("Roman@123"),
    )

    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)

    token = create_access_token(user.id)

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    authenticated_user = get_current_user(credentials, test_db)

    assert authenticated_user.id == user.id
    assert authenticated_user.email == user.email
    assert isinstance(authenticated_user, User)


def test_get_current_user_invalid_token(test_db):
    """Test that an invalid JWT raises 401."""

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="invalid.token.value",
    )

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(credentials, test_db)

    assert exc_info.value.status_code == 401


def test_get_current_user_expired_token(test_db):
    """Test that an expired JWT raises 401."""

    expired_payload = {
        "sub": "1",
        "exp": datetime.now(UTC) - timedelta(minutes=5),
    }

    token = jwt.encode(
        expired_payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(credentials, test_db)
        # If get_current_user() raises an HTTPException, the test continues.
        # If it doesn't raise that exception, the test fails.

    assert exc_info.value.status_code == 401


def test_get_current_user_not_found(test_db):
    """Test that a valid JWT for a nonexistent user raises 401."""

    token = create_access_token(999)

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token,
    )

    with pytest.raises(HTTPException) as exc_info:
        get_current_user(credentials, test_db)

    assert exc_info.value.status_code == 401
