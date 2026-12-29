"""Central API v1 router."""

from fastapi import APIRouter

from .endpoints import auth, categories, transactions

router = APIRouter(prefix="/api/v1")

router.include_router(auth.router)
router.include_router(transactions.router, prefix="/transactions")
router.include_router(categories.router, prefix="/categories")
