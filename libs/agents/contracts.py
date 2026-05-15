from typing import List, Optional, Literal
from pydantic import BaseModel


class AgentContext(BaseModel):
    request_id: str
    question: str


class IntentResult(BaseModel):
    intent: str
    confidence: float


class RetrievalResult(BaseModel):
    """
    Output of the RetrieverAgent.
    """

    chunks: list
    citations: list[str] = []
    confidence: float


class ComplianceResult(BaseModel):
    approved: bool
    risk_level: Literal["low", "medium", "high"]
    notes: Optional[str] = None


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
