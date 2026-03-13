# backend/app/database/init_analytics_db.py

from app.database.analytics_db import analytics_engine, AnalyticsBase
from app.models.analytics import SpendingFact, InvestmentFact

def init_analytics_db():
    AnalyticsBase.metadata.create_all(bind=analytics_engine)

if __name__ == "__main__":
    init_analytics_db()
    print("Analytics tables created successfully!")