import pandas as pd
from io import StringIO

# ─── CHASE CREDIT ───────────────────────────────────────────────────────────

CHASE_CREDIT_COLUMN_MAP = {
    "Transaction Date": "transaction_date",
    "Post Date": "post_date",
    "Description": "description",
    "Category": "bank_category",
    "Type": "type",
    "Amount": "amount",
    "Memo": "memo"
}

TRANSFER_KEYWORDS_CREDIT = [
    "payment thank you",
    "autopay"
]

def parse_chase_credit(contents: str) -> list[dict]:
    df = pd.read_csv(StringIO(contents))
    df.columns = df.columns.str.strip()
    df = df.rename(columns=CHASE_CREDIT_COLUMN_MAP)

    df["transaction_date"] = pd.to_datetime(df["transaction_date"], format="%m/%d/%Y").dt.date
    df["post_date"] = pd.to_datetime(df["post_date"], format="%m/%d/%Y").dt.date
    df["description"] = df["description"].str.strip()
    df["amount"] = df["amount"].astype(float)
    df["memo"] = df["memo"].fillna("")
    df["bank_category"] = df["bank_category"].fillna("")
    df["type"] = df["type"].fillna("")

    transactions = df.to_dict(orient="records")
    return transactions


# ─── CHASE CHECKING ──────────────────────────────────────────────────────────

CHASE_CHECKING_COLUMN_MAP = {
    "Details": "details",
    "Posting Date": "posting_date",
    "Description": "description",
    "Amount": "amount",
    "Type": "type",
    "Balance": "balance",
    "Check or Slip #": "check_or_slip"
}

TRANSFER_KEYWORDS_CHECKING = [
    "payment to chase card",
    "manual db-bkrg",
    "manual cr-bkrg",
    "banklink ach",
    "zelle payment",
    "acct_xfer",
    "loan_pmt"
]

def parse_chase_checking(contents: str) -> list[dict]:
    df = pd.read_csv(StringIO(contents), index_col=False)
    df.columns = df.columns.str.strip()
    df = df.rename(columns=CHASE_CHECKING_COLUMN_MAP)

    df["posting_date"] = pd.to_datetime(df["posting_date"], format="%m/%d/%Y").dt.date
    df["description"] = df["description"].str.strip()
    df["amount"] = df["amount"].astype(float)
    df["balance"] = pd.to_numeric(df["balance"], errors="coerce")
    df["type"] = df["type"].fillna("")
    df["check_or_slip"] = df["check_or_slip"].fillna("").astype(str)

    def is_transfer(row):
        desc = row["description"].lower()
        type_ = row["type"].lower()
        return any(kw in desc or kw in type_ for kw in TRANSFER_KEYWORDS_CHECKING)

    df["is_transfer"] = df.apply(is_transfer, axis=1)
    df = df.drop(columns=["details"], errors="ignore")

    return df.to_dict(orient="records")


# ─── CHASE INVESTMENT ─────────────────────────────────────────────────────────

CHASE_INVESTMENT_COLUMN_MAP = {
    "Trade Date": "trade_date",
    "Post Date": "post_date",
    "Settlement Date": "settlement_date",
    "Account Name": "account_name",
    "Account Number": "account_number",
    "Account Type": "account_type",
    "Type": "type_raw",                        # renamed to avoid conflict
    "Description": "description",
    "Cusip": "cusip",
    "Ticker": "ticker",
    "Security Type": "security_type",
    "Price USD": "price_usd",
    "Quantity": "quantity",
    "Amount USD": "amount_usd",
    "Income USD": "income_usd",
    "Balance": "balance",
    "Commissions USD": "commissions_usd",
    "Tran Code": "tran_code",                  # this is the real tran code
    "Tran Code Description": "tran_code_description",
}

TRANSFER_TRAN_CODES = ["BNK", "WDL", "DBS"]

def parse_chase_investment(contents: str) -> list[dict]:
    df = pd.read_csv(StringIO(contents))
    df.columns = df.columns.str.strip()
    print("INVESTMENT COLUMNS:", df.columns.tolist())
    print("DUPLICATE COLUMNS:", df.columns[df.columns.duplicated()].tolist())
    df = df.rename(columns=CHASE_INVESTMENT_COLUMN_MAP)

    for date_col in ["trade_date", "post_date", "settlement_date"]:
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce").dt.date

    for num_col in ["price_usd", "quantity", "amount_usd", "income_usd", "balance", "commissions_usd"]:
        if num_col in df.columns:
            df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    df["description"] = df["description"].str.strip()
    df["ticker"] = df["ticker"].fillna("")
    df["cusip"] = df["cusip"].fillna("")
    df["security_type"] = df["security_type"].fillna("")

    # auto detect transfers
    df["is_transfer"] = df["tran_code"].apply(
        lambda x: str(x).strip().upper() in TRANSFER_TRAN_CODES if x is not None and str(x) != "nan" else False
    )

    # drop columns we don't store
    df = df.drop(columns=["type_raw", "account_number", "local_currency", 
                           "price_local", "amount_local", "income_local",
                           "commissions_local", "broker", "check_number",
                           "tax_withheld", "g/l_short_usd", "g/l_short_local",
                           "g/l_long_usds", "g/l_long_local"], errors="ignore")

    return df.to_dict(orient="records")



# ─── ROUTER ───────────────────────────────────────────────────────────────────

PARSERS = {
    "chase_credit": parse_chase_credit,
    "chase_checking": parse_chase_checking,
    "chase_investment": parse_chase_investment,
}

def parse_csv(contents: str, bank_format: str) -> list[dict]:
    if bank_format not in PARSERS:
        raise ValueError(f"Unknown format: {bank_format}. Available: {list(PARSERS.keys())}")
    return PARSERS[bank_format](contents)