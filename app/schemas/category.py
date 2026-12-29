"""Category schemas.

Defines validation rules for category data entering and leaving the API.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CategoryCreate(BaseModel):
    """Schema for creating a new category."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(
        min_length=1,
        max_length=100,
        description="Category name.",
    )

    type: Literal["income", "expense"]


class CategoryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Category name.",
    )

    @model_validator(mode="before")
    @classmethod
    def reject_explicit_nulls(cls, data):
        """Reject empty updates and explicit null values."""

        if isinstance(data, dict):
            if not data:
                raise ValueError("At least one field must be provided.")

            for field, value in data.items():
                if value is None:
                    raise ValueError(f"{field} cannot be null.")

        return data


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    name: str
    type: Literal["income", "expense"]
