# backend/app/routes/transactions.py

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Query
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.models.transaction import (
    CreditTransaction,
    CheckingTransaction,
    InvestmentTransaction
)
from app.services.csv_parser import parse_csv
from app.database.analytics_db import AnalyticsSessionLocal
from app.services.etl_service import run_etl

router = APIRouter()


def save_credit_transactions(transactions, user_id, account_id, db):
    saved = []
    for t in transactions:
        record = CreditTransaction(
            user_id=user_id,
            account_id=account_id,
            transaction_date=t["transaction_date"],
            post_date=t["post_date"],
            description=t["description"],
            bank_category=t.get("bank_category", ""),
            type=t.get("type", ""),
            amount=t["amount"],
            memo=t.get("memo", "")
        )
        db.add(record)
        saved.append(record)
    return saved


def save_checking_transactions(transactions, user_id, account_id, db):
    saved = []
    for t in transactions:
        record = CheckingTransaction(
            user_id=user_id,
            account_id=account_id,
            posting_date=t["posting_date"],
            description=t["description"],
            amount=t["amount"],
            type=t.get("type", ""),
            balance=t.get("balance"),
            check_or_slip=t.get("check_or_slip", ""),
            is_transfer=t.get("is_transfer", False)
        )
        db.add(record)
        saved.append(record)
    return saved


def save_investment_transactions(transactions, user_id, account_id, db):
    saved = []
    for t in transactions:
        record = InvestmentTransaction(
            user_id=user_id,
            account_id=account_id,
            trade_date=t["trade_date"],
            post_date=t.get("post_date"),
            settlement_date=t.get("settlement_date"),
            account_name=t.get("account_name", ""),
            account_type=t.get("account_type", ""),
            tran_code=t.get("tran_code", ""),
            tran_code_description=t.get("tran_code_description", ""),
            description=t.get("description", ""),
            cusip=t.get("cusip", ""),
            ticker=t.get("ticker", ""),
            security_type=t.get("security_type", ""),
            quantity=t.get("quantity"),
            price_usd=t.get("price_usd"),
            amount_usd=t.get("amount_usd"),
            income_usd=t.get("income_usd"),
            balance=t.get("balance"),
            commissions_usd=t.get("commissions_usd"),
            is_transfer=t.get("is_transfer", False)
        )
        db.add(record)
        saved.append(record)
    return saved


SAVERS = {
    "chase_credit": save_credit_transactions,
    "chase_checking": save_checking_transactions,
    "chase_investment": save_investment_transactions,
}


@router.post("/upload")
async def upload_transactions(
    file: UploadFile = File(...),
    bank_format: str = Query(default="chase_credit"),
    account_id: int = Query(default=1),
    user_id: int = Query(default=1),
    db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a CSV")

    contents = await file.read()
    contents = contents.decode("utf-8")

    try:
        transactions = parse_csv(contents, bank_format)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    saver = SAVERS[bank_format]
    saved = saver(transactions, user_id, account_id, db)
    db.commit()
    
    analytics_db = AnalyticsSessionLocal()
    try:
        run_etl(user_id, db, analytics_db)
    finally:
        analytics_db.close()

    return {
        "message": f"Successfully uploaded {len(saved)} transactions",
        "count": len(saved),
        "format": bank_format,
        "account_id": account_id
    }




@router.get("/credit")
def get_credit_transactions(user_id: int = Query(default=1), db: Session = Depends(get_db)):
    return db.query(CreditTransaction).filter(CreditTransaction.user_id == user_id).all()


@router.get("/checking")
def get_checking_transactions(user_id: int = Query(default=1), db: Session = Depends(get_db)):
    return db.query(CheckingTransaction).filter(CheckingTransaction.user_id == user_id).all()


@router.get("/investments")
def get_investment_transactions(user_id: int = Query(default=1), db: Session = Depends(get_db)):
    return db.query(InvestmentTransaction).filter(InvestmentTransaction.user_id == user_id).all()