# backend/app/models/transaction.py

from sqlalchemy import Column, Integer, String, Numeric, Date, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database.db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False)
    created_at = Column(DateTime, default=func.now())


class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    account_name = Column(String(100), nullable=False)
    account_type = Column(String(50), nullable=False)  # credit, checking, investment
    institution = Column(String(100))
    created_at = Column(DateTime, default=func.now())


class CreditTransaction(Base):
    __tablename__ = "credit_transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    account_id = Column(Integer, ForeignKey("accounts.id"))

    # From CSV
    transaction_date = Column(Date, nullable=False)
    post_date = Column(Date, nullable=False)
    description = Column(String(500), nullable=False)
    bank_category = Column(String(255))
    type = Column(String(50))
    amount = Column(Numeric(10, 2), nullable=False)
    memo = Column(Text)

    # Your own fields
    predicted_category = Column(String(100))
    user_category = Column(String(100))
    is_reviewed = Column(Boolean, default=False)
    is_anomaly = Column(Boolean, default=False)

    created_at = Column(DateTime, default=func.now())


class CheckingTransaction(Base):
    __tablename__ = "checking_transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    account_id = Column(Integer, ForeignKey("accounts.id"))

    # From CSV
    posting_date = Column(Date, nullable=False)
    description = Column(String(500), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    type = Column(String(100))
    balance = Column(Numeric(10, 2))
    check_or_slip = Column(String(50))

    # Your own fields
    is_transfer = Column(Boolean, default=False)

    created_at = Column(DateTime, default=func.now())


class InvestmentTransaction(Base):
    __tablename__ = "investment_transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    account_id = Column(Integer, ForeignKey("accounts.id"))

    # From CSV
    trade_date = Column(Date, nullable=False)
    post_date = Column(Date)
    settlement_date = Column(Date)
    account_name = Column(String(100))
    account_type = Column(String(100))
    tran_code = Column(String(50))
    tran_code_description = Column(String(255))
    description = Column(Text)
    cusip = Column(String(50))
    ticker = Column(String(20))
    security_type = Column(String(100))
    quantity = Column(Numeric(15, 6))
    price_usd = Column(Numeric(15, 4))
    amount_usd = Column(Numeric(15, 2))
    income_usd = Column(Numeric(15, 2))
    balance = Column(Numeric(15, 2))
    commissions_usd = Column(Numeric(15, 2))

    # Your own fields
    is_transfer = Column(Boolean, default=False)

    created_at = Column(DateTime, default=func.now())