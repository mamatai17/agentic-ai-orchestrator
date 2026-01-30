from typing import List, Dict, Any
from langchain.tools import tool
from src.tools.sql_tool import run_sql
from src.tools.vector_tool import search as vector_search
from src.tools.python_tool import safe_calc

@tool("sql_analytics")
def sql_analytics(query: str):
    """
    Run a read-only SQL query against the analytics SQLite database.
    Allowed table: transactions
    """
    # Guardrail: prevent hallucinated tables
    lowered = query.lower()
    if "from" in lowered and "transactions" not in lowered:
        raise ValueError(
            "Invalid SQL: only the 'transactions' table exists. "
            "Use FROM transactions."
        )

    rows, _lat = run_sql(query)
    return rows

@tool("doc_search")
def doc_search(query: str) -> List[Dict[str, Any]]:
    """
    Search internal markdown docs for relevant snippets.
    Returns a list of {doc_id, score, text}.
    """
    results, _lat = vector_search(query, top_k=4)
    # keep only what the model needs
    return [{"doc_id": r["doc_id"], "score": r["score"], "text": r["text"]} for r in results]

@tool("safe_calc")
def safe_calc_tool(expr: str) -> Dict[str, Any]:
    """
    Safely evaluate a basic math expression.
    Allowed: + - * / ** and parentheses.
    """
    out, _lat = safe_calc(expr)
    return out
