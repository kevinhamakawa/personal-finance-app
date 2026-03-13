# backend/app/routes/transactions.py

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.models.transaction import Transaction
from app.services.csv_parser import parse_csv

router = APIRouter()

@router.post("/upload")
async def upload_transactions(
    file: UploadFile = File(...),
    bank_format: str = Query(default="chase_credit"),
    user_id: int = Query(default=1),  # hardcoded for now, will come from auth later
    db: Session = Depends(get_db)
):
    # check it's a CSV
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a CSV")

    # read file contents
    contents = await file.read()
    contents = contents.decode("utf-8")

    # parse it
    try:
        transactions = parse_csv(contents, bank_format)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # save to database
    saved = []
    for t in transactions:
        transaction = Transaction(
            user_id=user_id,
            transaction_date=t["transaction_date"],
            post_date=t["post_date"],
            description=t["description"],
            bank_category=t["bank_category"],
            type=t["type"],
            amount=t["amount"],
            memo=t["memo"]
        )
        db.add(transaction)
        saved.append(transaction)

    db.commit()

    return {
        "message": f"Successfully uploaded {len(saved)} transactions",
        "count": len(saved)
    }


@router.get("/")
def get_transactions(
    user_id: int = Query(default=1),
    db: Session = Depends(get_db)
):
    transactions = db.query(Transaction).filter(Transaction.user_id == user_id).all()
    return transactions