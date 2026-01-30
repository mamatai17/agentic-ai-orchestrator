import time
from typing import Dict, Any

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from src.langchain_tools import sql_analytics, doc_search, safe_calc_tool

TOOLS = [sql_analytics, doc_search, safe_calc_tool]

SYSTEM_PROMPT = """You are an enterprise analytics assistant.

You have access to the following tools:
- sql_analytics: run read-only SQL queries
- doc_search: search internal markdown documentation
- safe_calc: perform basic math calculations

IMPORTANT DATABASE SCHEMA (DO NOT GUESS):
There is exactly ONE table:

Table name: transactions
Columns:
- customer_id (TEXT)
- segment (TEXT)  -- values: SMB, MidMarket, Enterprise
- month (TEXT, YYYY-MM)
- revenue (INTEGER)
- is_churned (INTEGER, 0 or 1)

Rules:
- You MUST only query the table named 'transactions'
- NEVER invent table or column names
- Use SUM(is_churned) to count churned customers
- Use COUNT(DISTINCT customer_id) for customer counts

Always alias aggregated fields:
- SUM(is_churned) AS churn_count
- COUNT(DISTINCT customer_id) AS customer_count

If the user asks "why" or asks to "cite docs":
- You MUST call doc_search
- In 'Citations:', list doc_ids as plain text bullets (no links)

Be concise and accurate.
"""


def run_langchain_agent(user_query: str) -> Dict[str, Any]:
    """
    Runs a real LangChain agent (create_agent).
    Returns:
      - final_answer (string)
      - messages (agent message trace, including tool calls/results)
      - latency_s
    """
    model = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

    agent = create_agent(
        model=model,
        tools=TOOLS,
        system_prompt=SYSTEM_PROMPT,
    )

    t0 = time.time()
    result = agent.invoke({
        "messages": [{"role": "user", "content": user_query}]
    })
    latency = time.time() - t0

    # result is a dict with "messages" (conversation history)
    messages = result.get("messages", [])
    final_answer = ""
    if messages:
        # final message content is usually the final assistant answer
        final_answer = messages[-1].get("content", "") if isinstance(messages[-1], dict) else getattr(messages[-1], "content", "")

    return {
        "final_answer": final_answer,
        "messages": messages,
        "latency_s": latency,
    }
