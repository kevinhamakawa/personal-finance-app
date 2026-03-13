import pandas as pd
from datetime import datetime
from io import StringIO

# Column mapping for Chase credit card format
# key = what Chase calls it, value = what we call it internally
CHASE_CREDIT_COLUMN_MAP = {
    "Transaction Date": "transaction_date",
    "Post Date": "post_date",
    "Description": "description",
    "Category": "bank_category",
    "Type": "type",
    "Amount": "amount",
    "Memo": "memo"
}

def parse_chase_credit(contents: str) -> list[dict]:
    """
    Parse a Chase credit card CSV export.
    Returns a list of transaction dicts ready to be saved to the database.
    """
    df = pd.read_csv(StringIO(contents))

    # strip whitespace from column names (Chase sometimes adds spaces)
    df.columns = df.columns.str.strip()

    df = df.rename(columns=CHASE_CREDIT_COLUMN_MAP)

    # parse dates
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], format="%m/%d/%Y").dt.date
    df["post_date"] = pd.to_datetime(df["post_date"], format="%m/%d/%Y").dt.date

    # clean up
    df["description"] = df["description"].str.strip()
    df["amount"] = df["amount"].astype(float)
    df["memo"] = df["memo"].fillna("")
    df["bank_category"] = df["bank_category"].fillna("")
    df["type"] = df["type"].fillna("")

    # convert to list of dicts
    transactions = df.to_dict(orient="records")

    return transactions


# this is where you'll add more formats later
PARSERS = {
    "chase_credit": parse_chase_credit,
}

def parse_csv(contents: str, bank_format: str) -> list[dict]:
    """
    Main entry point. Takes raw CSV contents and a format string,
    returns a list of transaction dicts.
    """
    if bank_format not in PARSERS:
        raise ValueError(f"Unknown bank format: {bank_format}. Available: {list(PARSERS.keys())}")

    return PARSERS[bank_format](contents)