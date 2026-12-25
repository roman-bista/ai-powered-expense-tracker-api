# This file will contain application-level exceptions, independent of FastAPI.


class TransactionNotFoundError(Exception):
    """Raised when a transaction is not found for the given user."""
