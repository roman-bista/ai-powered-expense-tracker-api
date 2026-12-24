from fastapi import APIRouter

from .endpoints import transactions

router = APIRouter(prefix="/api/v1")

router.include_router(
    transactions.router,
    prefix="/transactions"
)

