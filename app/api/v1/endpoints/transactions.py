"""
Transaction API Endpoints

Handles authenticated transaction operations.

Responsibilities:
- Require JWT authentication.
- Retrieve transactions from the database.
- Create new transactions.
- Update existing transactions.
- Delete existing transactions.
- Ensure users can only access their own transactions.
"""

from fastapi import APIRouter, Depends, HTTPException, Response, status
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
    delete_transaction,
    update_transaction,
)

# Create a router to group all transaction-related endpoints.
router = APIRouter(tags=["Transactions"])


# GET: Retrieve all transactions belonging to the authenticated user.
@router.get("/", response_model=list[TransactionResponse])
def get_transactions(
    current_user: User = Depends(get_current_user),  # noqa: B008
    db: Session = Depends(get_db),  # noqa: B008
) -> list[TransactionResponse]:
    """Retrieve all transactions belonging to the authenticated user."""

    # Filter transactions using the authenticated user's ID.
    # This prevents users from accessing other users' transactions.
    statement = select(Transaction).where(Transaction.user_id == current_user.id)

    # Execute the query and retrieve all matching transactions.
    transactions = db.scalars(statement).all()

    return transactions


# POST: Create a new transaction for the authenticated user.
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

    # Call the service layer to handle transaction creation.
    # The user ID comes from the JWT-authenticated user, not the request body.
    new_transaction = create_transaction(
        db=db,
        user_id=current_user.id,
        transaction_data=transaction_data,
    )

    return new_transaction


# PATCH: Partially update an existing transaction.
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

    # Call the service layer with the transaction ID and authenticated user ID.
    updated_transaction = update_transaction(
        db=db,
        transaction_id=transaction_id,
        user_id=current_user.id,
        update_data=update_data,
    )

    # Return 404 if the transaction doesn't exist or belongs to another user.
    if updated_transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    return updated_transaction


# DELETE: Delete an existing transaction.
@router.delete(
    "/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_transaction_endpoint(
    transaction_id: int,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> Response:
    """Delete a transaction belonging to the authenticated user."""

    # Call the service layer to find and delete the transaction.
    # Both transaction ID and user ID are checked in the service.
    deleted = delete_transaction(
        db=db,
        transaction_id=transaction_id,
        user_id=current_user.id,
    )

    # Return 404 if the transaction doesn't exist or isn't owned by this user.
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found",
        )

    # Return 204 to indicate successful deletion without a response body.
    return Response(status_code=status.HTTP_204_NO_CONTENT)
