
"""
Transaction Schemas

This module defines Pydantic schemas for validating transaction
data received through the Expense Tracker API.

Responsibilities:
- Validate transaction amounts.
- Validate transaction descriptions.
- Restrict transaction types to income or expense.
- Reject unexpected fields from client requests.
"""



from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TransactionCreate(BaseModel):
    """
    Schema for creating a new transaction.

    Validates the incoming request data before it reaches
    the API endpoint and business logic.

    Note:
    - user_id is not accepted from the client.
    - The backend obtains user identity from the verified JWT.
    """

    model_config = ConfigDict(extra="forbid")
    # "When someone sends data to create a transaction, only accept the fields we have defined. Reject everything else."

    amount: Decimal = Field(
        gt=0,
        description="Transaction amount. Must be greater than zero.",
    )

    description: str = Field(
        min_length=3,
        max_length=300,
        description="Description of the transaction.",
    )

    type: Literal["income", "expense"] = Field(
        description="Transaction type: income or expense.",
    )
