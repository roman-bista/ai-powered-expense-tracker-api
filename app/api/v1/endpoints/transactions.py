from fastapi import APIRouter

router = APIRouter(
    tags=["Transactions"]
)


@router.get("/")
async def get_transactions():
    return {"message": "Transaction endpoint"}