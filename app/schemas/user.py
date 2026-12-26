"""Pydantic schemas for user registration."""

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Validate user registration input."""

    email: EmailStr
    phone_number: str = Field(min_length=9, max_length=10)
    password: str = Field(min_length=8)
