from fastapi import FastAPI
from app.routes import transactions

app = FastAPI(title="Personal Finance API")

app.include_router(transactions.router, prefix="/transactions", tags=["transactions"])

@app.get("/")
def root():
    return {"message": "Personal Finance API is running"}