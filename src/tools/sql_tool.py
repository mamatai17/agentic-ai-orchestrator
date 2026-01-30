import sqlite3
from pathlib import Path
import pandas as pd
import time

DB_PATH = Path("data/analytics.db")
CSV_PATH = Path("data/transactions.csv")

def init_db() -> None:
    """
    Loads transactions.csv into a SQLite database table called 'transactions'.
    Safe to call multiple times (it replaces the table).
    """
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Missing {CSV_PATH}. Create data/transactions.csv first.")

    df = pd.read_csv(CSV_PATH)

    conn = sqlite3.connect(DB_PATH)
    try:
        df.to_sql("transactions", conn, if_exists="replace", index=False)
    finally:
        conn.close()

def run_sql(query: str):
    """
    Executes a SQL query and returns (result_rows, latency_seconds)
    where result_rows is a list[dict].
    """
    t0 = time.time()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.cursor()
        cur.execute(query)
        rows = cur.fetchall()
        result = [dict(r) for r in rows]
        return result, (time.time() - t0)
    finally:
        conn.close()
