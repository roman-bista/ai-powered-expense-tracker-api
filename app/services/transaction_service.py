"""
Transaction Service

Handles transaction-related business logic.

Responsibilities:
- Create transactions.
- Update existing transactions.
- Enforce transaction business rules.
- Coordinate repository operations.
"""


from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate


def create_transaction(db:Session, user_id: int,transaction_data: TransactionCreate) -> Transaction:
    # We are building a service-layer function responsible for creating and saving a transaction in PostgreSQL.
    """1. db — to communicate with PostgreSQL.
    2. user_id — to know who owns the transaction.
    3. transaction_data — to know what we need to save (amount, description and type)."""
    new_transaction = Transaction(
    user_id=user_id,
    amount=transaction_data.amount,
    description=transaction_data.description,
    type=transaction_data.type,
)   
    db.add(new_transaction)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise #The raise means stop the current function and send the original error to the caller.
    db.refresh(new_transaction)

    return new_transaction
    




def update_transaction(transaction_id: int, user_id: int, update_data: dict):
    """
    Update a transaction belonging to the authenticated user.

    Args:
        transaction_id: ID of the transaction to update.
        user_id: ID of the authenticated transaction owner.
        update_data: Fields provided for the partial update.

    Returns:
        The updated transaction.
    """
