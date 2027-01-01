"""
Transaction Schemas

Defines Pydantic schemas for validating transaction data
received through the Expense Tracker API.

Responsibilities:
- Validate transaction creation requests.
- Validate partial transaction update requests.
- Restrict transaction types to income or expense.
- Reject unexpected fields and explicit null values in updates.
"""

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class TransactionCreate(BaseModel):
    """Schema for creating a new transaction."""

    model_config = ConfigDict(extra="forbid")

    amount: Decimal = Field(
        gt=0,
        description="Transaction amount. Must be greater than zero.",
    )

    description: str = Field(
        min_length=3,
        max_length=300,
        description="Description of the transaction.",
    )

    type: Literal["income", "expense"]


class TransactionUpdate(BaseModel):
    """Schema for partially updating an existing transaction."""

    model_config = ConfigDict(extra="forbid")

    amount: Decimal | None = Field(
        default=None,
        gt=0,
        description="Updated transaction amount.",
    )

    description: str | None = Field(
        default=None,
        min_length=3,
        max_length=300,
        description="Updated transaction description.",
    )

    type: Literal["income", "expense"] | None = None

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


class TransactionResponse(BaseModel):
    """Schema for returning transaction information."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    amount: Decimal
    description: str
    type: Literal["income", "expense"]
    created_at: datetime
