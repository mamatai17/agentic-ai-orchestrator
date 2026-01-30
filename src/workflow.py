import uuid
import time
import json
from src.lc_agent import run_langchain_agent
from src.logging_setup import get_logger
from src.schemas import RunResponse, ToolCall
from src.guardrails import validate_user_query, MAX_TOOL_CALLS
from src.router import route

from src.tools.sql_tool import init_db, run_sql
from src.tools.vector_tool import search as vector_search
from src.tools.python_tool import safe_calc

logger = get_logger("orchestrator")


def _tool_call(trace_id: str, tool_name: str, fn, input_preview: str, retries: int = 1):
    last_err = None
    for attempt in range(retries + 1):
        try:
            result, latency = fn()
            logger.info(
                "tool_call",
                extra={"trace_id": trace_id, "tool": tool_name, "ok": True, "latency_s": latency},
            )
            return result, ToolCall(
                tool=tool_name,
                ok=True,
                latency_s=float(round(latency, 6)),
                input_preview=input_preview[:160],
            )

        except Exception as e:
            last_err = str(e)
            logger.info(
                "tool_call",
                extra={"trace_id": trace_id, "tool": tool_name, "ok": False, "latency_s": 0.0},
            )
            if attempt >= retries:
                return None, ToolCall(
                    tool=tool_name,
                    ok=False,
                    latency_s=0.0,
                    input_preview=input_preview[:160],
                    error=last_err,
                )
            time.sleep(0.2 * (attempt + 1))



def run_workflow(user_query: str):
    trace_id = str(uuid.uuid4())
    t0 = time.time()
    q = validate_user_query(user_query)

    init_db()

    # Run LangChain agent
    agent_out = run_langchain_agent(q)

    tool_trace = []
    sources = []

    for m in agent_out.get("messages", []):
        # LangGraph tool messages usually have these attributes
        tool_name = getattr(m, "name", None) or getattr(m, "tool", None)
        content = getattr(m, "content", None)

        if tool_name:
            tool_trace.append(ToolCall(
                tool=tool_name,
                ok=True,
                latency_s=0.0,
                input_preview=str(content)[:160],
                error=None
            ))

        # If this is doc_search output, extract sources
        if tool_name == "doc_search":
            data = content

            # Sometimes content comes back as a JSON string. Convert it if needed.
            if isinstance(data, str):
                try:
                    data = json.loads(data)
                except Exception:
                    data = None

            if isinstance(data, list):
                for r in data:
                    if isinstance(r, dict) and "doc_id" in r:
                        sources.append({
                            "doc_id": r.get("doc_id"),
                            "score": r.get("score"),
                            "snippet": (r.get("text") or "")[:260],
                        })

    resp = RunResponse(
        trace_id=trace_id,
        final_answer=agent_out["final_answer"],
        sources=sources,
        tool_trace=tool_trace,
    )

    logger.info("workflow_done", extra={"trace_id": trace_id, "ok": True, "latency_s": time.time() - t0})
    return resp.model_dump()