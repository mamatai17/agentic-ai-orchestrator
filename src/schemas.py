from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional

class ToolCall(BaseModel):
    tool: str
    ok: bool
    latency_s: float
    input_preview: str
    error: Optional[str] = None

class RunResponse(BaseModel):
    trace_id: str
    final_answer: str
    sources: List[Dict[str, Any]] = Field(default_factory=list)
    tool_trace: List[ToolCall] = Field(default_factory=list)
