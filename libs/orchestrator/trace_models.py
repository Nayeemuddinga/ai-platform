from typing import Any, Optional
from pydantic import BaseModel


class AgentTrace(BaseModel):
    agent: str
    duration_ms: float
    input_summary: Optional[str] = None
    output_summary: Optional[str] = None
    metadata: dict[str, Any] = {}


class WorkflowTrace(BaseModel):
    request_id: str
    question: str
    agents: list[AgentTrace] = []
    total_duration_ms: float = 0.0
    final_action: Optional[str] = None
    confidence: Optional[float] = None
    risk_level: Optional[str] = None
