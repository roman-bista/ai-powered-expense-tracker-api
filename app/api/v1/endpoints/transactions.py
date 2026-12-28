
"""
Transaction API Endpoints

Handles authenticated transaction operations.

Responsibilities:
- Require JWT authentication.
- Retrieve transactions from the database.
- Create new transactions.
- Ensure users can only access their own transactions.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.transaction import TransactionCreate, TransactionResponse
from app.services.transaction_service import create_transaction

router = APIRouter(tags=["Transactions"])


@router.get("/", response_model=list[TransactionResponse])
def get_transactions(
    current_user: User = Depends(get_current_user),  # noqa: B008
    db: Session = Depends(get_db),  # noqa: B008
) -> list[TransactionResponse]:
    """Retrieve all transactions belonging to the authenticated user."""

    # Only retrieve transactions owned by the logged-in user.
    statement = select(Transaction).where(
        Transaction.user_id == current_user.id
    )

    transactions = db.scalars(statement).all()

    return transactions


@router.post("/",response_model=TransactionResponse,status_code=status.HTTP_201_CREATED,)

def create_transaction_endpoint(
    transaction_data: TransactionCreate,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(get_current_user),  # noqa: B008
) -> TransactionResponse:
    """Create a transaction for the authenticated user."""

    # Pass the database session, authenticated user ID,
    # and validated transaction data to the service.
    new_transaction = create_transaction(
        db,
        current_user.id,
        transaction_data,
    )

    return new_transaction
