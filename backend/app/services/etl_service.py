# backend/app/services/etl_service.py

from sqlalchemy.orm import Session
from app.models.transaction import CreditTransaction, CheckingTransaction, InvestmentTransaction, Account
from app.models.analytics import SpendingFact, InvestmentFact


def get_account_name(account_id: int, source_db: Session) -> str:
    account = source_db.query(Account).filter(Account.id == account_id).first()
    return account.account_name if account else "Unknown"


def run_etl(user_id: int, source_db: Session, analytics_db: Session):
    run_spending_etl(user_id, source_db, analytics_db)
    run_investment_etl(user_id, source_db, analytics_db)
    analytics_db.commit()


def run_spending_etl(user_id: int, source_db: Session, analytics_db: Session):
    # get existing source_ids already loaded so we don't duplicate
    existing_credit = set(
        row.source_id for row in analytics_db.query(SpendingFact.source_id)
        .filter(SpendingFact.user_id == user_id, SpendingFact.source_table == "credit_transactions")
        .all()
    )
    existing_checking = set(
        row.source_id for row in analytics_db.query(SpendingFact.source_id)
        .filter(SpendingFact.user_id == user_id, SpendingFact.source_table == "checking_transactions")
        .all()
    )

    # pull credit transactions — exclude payments
    credit_txns = source_db.query(CreditTransaction).filter(
        CreditTransaction.user_id == user_id,
        CreditTransaction.type != "Payment"
    ).all()

    for t in credit_txns:
        if t.id in existing_credit:
            continue
        account_name = get_account_name(t.account_id, source_db)
        fact = SpendingFact(
            user_id=user_id,
            date=t.transaction_date,
            description=t.description,
            amount=abs(float(t.amount)),   # always positive
            category=t.bank_category or None,
            account_type="credit",
            account_name=account_name,
            source_table="credit_transactions",
            source_id=t.id
        )
        analytics_db.add(fact)

    # pull checking transactions — exclude transfers
    checking_txns = source_db.query(CheckingTransaction).filter(
        CheckingTransaction.user_id == user_id,
        CheckingTransaction.is_transfer == False
    ).all()

    for t in checking_txns:
        if t.id in existing_checking:
            continue
        account_name = get_account_name(t.account_id, source_db)
        fact = SpendingFact(
            user_id=user_id,
            date=t.posting_date,
            description=t.description,
            amount=abs(float(t.amount)),   # always positive
            category=None,                 # checking has no bank category
            account_type="checking",
            account_name=account_name,
            source_table="checking_transactions",
            source_id=t.id
        )
        analytics_db.add(fact)


def run_investment_etl(user_id: int, source_db: Session, analytics_db: Session):
    existing_investment = set(
        row.source_id for row in analytics_db.query(InvestmentFact.source_id)
        .filter(InvestmentFact.user_id == user_id)
        .all()
    )

    investment_txns = source_db.query(InvestmentTransaction).filter(
        InvestmentTransaction.user_id == user_id
    ).all()

    for t in investment_txns:
        if t.id in existing_investment:
            continue
        fact = InvestmentFact(
            user_id=user_id,
            date=t.trade_date,
            description=t.description,
            ticker=t.ticker or None,
            security_type=t.security_type or None,
            tran_code=t.tran_code or None,
            tran_code_description=t.tran_code_description or None,
            quantity=t.quantity,
            amount_usd=abs(float(t.amount_usd)) if t.amount_usd else None,
            is_transfer=t.is_transfer,
            source_id=t.id
        )
        analytics_db.add(fact)