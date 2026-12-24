from fastapi import FastAPI

app = FastAPI(
    title="AI-Powered Expense Tracker API",
    description="Personal finance management and AI-powered insights",
    version="1.0.0"
)
@app.get("/")
async def home():
    return {"message":"welcome"}