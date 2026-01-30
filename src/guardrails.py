MAX_TOOL_CALLS = 6
MAX_QUERY_CHARS = 800

def validate_user_query(q: str) -> str:
    q = q.strip()
    if not q:
        raise ValueError("Empty query.")
    if len(q) > MAX_QUERY_CHARS:
        raise ValueError("Query too long.")
    return q
