"""Pydantic schemas for user registration and responses."""

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    """Validate user registration input."""

    email: EmailStr
    phone_number: str = Field(min_length=9, max_length=10)
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    """Define the public user response format."""

    model_config = ConfigDict(from_attributes=True)
    """It creates a response equivalent to:
    {
  "id": 1,
  "email": "roman@example.com",
  "phone_number": "9800000000"
}"""

    id: int
    email: EmailStr
    phone_number: str


class UserRegistrationResponse(BaseModel):
    """Define the successful registration response."""

    message: str
    user: UserResponse


class UserLogin(BaseModel):
    """Validate user login credentials."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Define the JWT authentication response."""

    access_token: str
    token_type: str
