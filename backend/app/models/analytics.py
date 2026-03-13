from sqlalchemy import Column, Integer, String, Numeric, Date, Boolean, DateTime
from sqlalchemy.sql import func
from app.database.analytics_db import AnalyticsBase


class SpendingFact(AnalyticsBase):
    __tablename__ = "spending_facts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    date = Column(Date, nullable=False)
    description = Column(String(500), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)  # always positive
    category = Column(String(100))                    # null until ML runs
    account_type = Column(String(50))                 # 'credit' or 'checking'
    account_name = Column(String(100))
    source_table = Column(String(50))                 # 'credit_transactions' or 'checking_transactions'
    source_id = Column(Integer)                       # original row id for traceability
    created_at = Column(DateTime, default=func.now())


class InvestmentFact(AnalyticsBase):
    __tablename__ = "investment_facts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    date = Column(Date, nullable=False)
    description = Column(String(500))
    ticker = Column(String(20))
    security_type = Column(String(100))
    tran_code = Column(String(50))
    tran_code_description = Column(String(255))
    quantity = Column(Numeric(15, 6))
    amount_usd = Column(Numeric(15, 2))              # always positive
    is_transfer = Column(Boolean, default=False)
    source_id = Column(Integer)
    created_at = Column(DateTime, default=func.now())