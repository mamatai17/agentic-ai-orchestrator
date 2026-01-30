from .sql_tool import init_db, run_sql

if __name__ == "__main__":
    init_db()
    print("DB initialized at data/analytics.db")

    rows, latency = run_sql(
        "SELECT segment, COUNT(DISTINCT customer_id) AS customers "
        "FROM transactions GROUP BY segment;"
    )
    print(f"Sanity query latency: {latency:.4f}s")
    print(rows)
