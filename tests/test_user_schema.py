
"""Tests for user registration schemas."""

import pytest
from pydantic import ValidationError

from app.schemas.user import UserCreate


def test_user_create():
    user = UserCreate(
        email="roman@example.com",
        phone_number="9800000000",
        password="Roman@123",
    )

    assert user.email == "roman@example.com"
    assert user.phone_number == "9800000000"
    assert user.password == "Roman@123"


def test_user_create_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(
            email="invalid-email",
            phone_number="9800000000",
            password="Roman@123",
        )


def test_user_create_short_password():
    with pytest.raises(ValidationError):
        UserCreate(
            email="roman@example.com",
            phone_number="9800000000",
            password="1234567",
        )
"""Step by step:
1. Pytest enters pytest.raises(ValidationError).
2. It executes UserCreate(...).
3. Pydantic checks the password length.
4. Password has 7 characters, but minimum is 8.
5. Pydantic raises ValidationError.
6. Pytest catches the expected exception.
7. Test PASSED"""



@pytest.mark.parametrize("phone_number", ["98000000", "98000000000"])
def test_user_create_invalid_phone_number(phone_number):
    with pytest.raises(ValidationError):
        UserCreate(
            email="roman@example.com",
            phone_number=phone_number,
            password="Roman@123",
        )
