"""
Transaction Service

Handles transaction-related business logic.

Responsibilities:
- Create transactions.
- Update existing transactions.
- Enforce transaction business rules.
- Coordinate repository operations.
"""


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
