
"""
Transaction API Endpoints

Handles authenticated transaction retrieval.

Responsibilities:
- Require JWT authentication.
- Retrieve transactions from the database.
- Ensure users can only access their own transactions.
"""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.transaction import TransactionResponse

router = APIRouter(tags=["Transactions"])


@router.get("/", response_model=list[TransactionResponse])
def get_transactions(
    current_user: User = Depends(get_current_user), # noqa: B008
    db: Session = Depends(get_db),    # noqa: B008
):
    """Retrieve all transactions belonging to the authenticated user."""

    statement = select(Transaction).where(
        Transaction.user_id == current_user.id
    )

    transactions = db.scalars(statement).all()

    return transactions
