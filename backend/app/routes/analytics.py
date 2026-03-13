from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.database.analytics_db import get_analytics_db
from app.models.analytics import SpendingFact, InvestmentFact

router = APIRouter()


@router.get("/spending/monthly")
def get_monthly_spending(
    user_id: int = Query(default=1),
    db: Session = Depends(get_analytics_db)
):
    results = (
        db.query(
            extract("year", SpendingFact.date).label("year"),
            extract("month", SpendingFact.date).label("month"),
            func.sum(SpendingFact.amount).label("total")
        )
        .filter(SpendingFact.user_id == user_id)
        .group_by("year", "month")
        .order_by("year", "month")
        .all()
    )

    return [
        {
            "date": f"{int(r.year)}-{int(r.month):02d}",
            "total": round(float(r.total), 2)
        }
        for r in results
    ]


@router.get("/spending/yearly")
def get_yearly_spending(
    user_id: int = Query(default=1),
    db: Session = Depends(get_analytics_db)
):
    results = (
        db.query(
            extract("year", SpendingFact.date).label("year"),
            func.sum(SpendingFact.amount).label("total")
        )
        .filter(SpendingFact.user_id == user_id)
        .group_by("year")
        .order_by("year")
        .all()
    )

    return [
        {
            "date": str(int(r.year)),
            "total": round(float(r.total), 2)
        }
        for r in results
    ]


@router.get("/spending/by-category")
def get_spending_by_category(
    user_id: int = Query(default=1),
    db: Session = Depends(get_analytics_db)
):
    results = (
        db.query(
            SpendingFact.category,
            func.sum(SpendingFact.amount).label("total")
        )
        .filter(SpendingFact.user_id == user_id)
        .group_by(SpendingFact.category)
        .order_by(func.sum(SpendingFact.amount).desc())
        .all()
    )

    return [
        {
            "category": r.category or "Uncategorized",
            "total": round(float(r.total), 2)
        }
        for r in results
    ]


@router.get("/investments/balance")
def get_investment_balance(
    user_id: int = Query(default=1),
    db: Session = Depends(get_analytics_db)
):
    # get the latest balance entry per month
    results = (
        db.query(
            extract("year", InvestmentFact.date).label("year"),
            extract("month", InvestmentFact.date).label("month"),
            func.max(InvestmentFact.date).label("latest_date")
        )
        .filter(
            InvestmentFact.user_id == user_id,
            InvestmentFact.is_transfer == False
        )
        .group_by("year", "month")
        .order_by("year", "month")
        .all()
    )

    data = []
    for r in results:
        # get the balance from the last transaction of that month
        last = (
            db.query(InvestmentFact)
            .filter(
                InvestmentFact.user_id == user_id,
                InvestmentFact.date == r.latest_date
            )
            .order_by(InvestmentFact.id.desc())
            .first()
        )
        if last and last.amount_usd:
            data.append({
                "date": f"{int(r.year)}-{int(r.month):02d}",
                "balance": round(float(last.amount_usd), 2)
            })

    return data