import re

def route(query: str) -> str:
    """
    Rule-based router.

    Key idea:
    - If user asks for 'why', 'cite', 'docs', etc → we need retrieval + analytics → hybrid
    - Otherwise route to single best tool.
    """
    q = query.lower()

    wants_explanations_or_citations = any(k in q for k in ["why", "reason", "because", "cite", "citation", "source", "docs", "document", "policy", "sla"])
    has_analytics_intent = any(k in q for k in ["segment", "churn", "revenue", "customers", "database", "table", "sql"])
    wants_math = re.search(r"\d", q) and any(k in q for k in ["calculate", "compute", "percent", "ratio", "avg", "average", "%"])

    if wants_explanations_or_citations and has_analytics_intent:
        return "hybrid"

    if wants_math:
        return "python"

    if has_analytics_intent:
        return "sql"

    if wants_explanations_or_citations:
        return "vector"

    return "hybrid"
