from typing import List, Optional, Literal
from pydantic import BaseModel


class AgentContext(BaseModel):
    request_id: str
    question: str


class RetrievedChunk(BaseModel):
    text: str
    source: Optional[str] = None
    score: Optional[float] = None


class IntentResult(BaseModel):
    intent: str
    confidence: float


class RetrievalResult(BaseModel):
    chunks: List[RetrievedChunk]
    confidence: float


class ComplianceResult(BaseModel):
    approved: bool
    risk_level: Literal["low", "medium", "high"]
    confidence: float
    citations: List[str] = []


class SummaryResult(BaseModel):
    answer: str
    confidence: float


class RouterResult(BaseModel):
    recommended_action: Literal[
        "respond",
        "invoke_tool",
        "human_review",
    ]
    confidence: float
    target_tool: Optional[str] = None


class WorkflowResult(BaseModel):
    request_id: str
    final_answer: Optional[str] = None
    recommended_action: str
    confidence: float
    risk_level: str
    citations: List[str] = []