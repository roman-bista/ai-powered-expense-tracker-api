from fastapi import FastAPI

from app.api.v1.router import router as api_router

app = FastAPI(
    title="AI-Powered Expense Tracker API",
    description="Personal finance management and AI-powered insights",
    version="1.0.0",
)

app.include_router(api_router)


@app.get("/")
async def home():
    return {"message": "welcome"}
