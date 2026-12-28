
"""
Transaction API Endpoints

Handles authenticated transaction operations.

Responsibilities:
- Require JWT authentication.
- Retrieve transactions from the database.
- Create new transactions.
- Update existing transactions.
- Ensure users can only access their own transactions.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.transaction import (
    TransactionCreate,
    TransactionResponse,
    TransactionUpdate,
)
from app.services.transaction_service import (
    create_transaction,
    update_transaction,
)

router = APIRouter(tags=["Transactions"])


@router.get("/", response_model=list[TransactionResponse])
def get_transactions(
    current_user: User = Depends(get_current_user),  # noqa: B008
    db: Session = Depends(get_db),  # noqa: B008
) -> list[TransactionResponse]:
    """Retrieve all transactions belonging to the authenticated user."""

    statement = select(Transaction).where(
        Transaction.user_id == current_user.id
    )

    transactions = db.scalars(statement).all()

    return transactions


@router.post(
    "/",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_transaction_endpoint(
    transaction_data: TransactionCreate,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> TransactionResponse:
    """Create a transaction for the authenticated user."""

    new_transaction = create_transaction(
        db,
        current_user.id,
        transaction_data,
    )

    return new_transaction


@router.patch(
    "/{transaction_id}",
    response_model=TransactionResponse,
)
def update_transaction_endpoint(
    transaction_id: int,
    update_data: TransactionUpdate,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> TransactionResponse:
    """Update a transaction belonging to the authenticated user."""

    updated_transaction = update_transaction(
        db,
        transaction_id,
        current_user.id,
        update_data,
    )

    if updated_transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    return updated_transaction
