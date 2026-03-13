from sqlalchemy import Column, Integer, String, Numeric, Date, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database.db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False)
    created_at = Column(DateTime, default=func.now())


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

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