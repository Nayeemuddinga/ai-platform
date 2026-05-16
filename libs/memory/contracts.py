from typing import Optional
from pydantic import BaseModel, Field


class SessionMessage(BaseModel):
    role: str
    content: str
    timestamp: Optional[str] = None


class SemanticMemory(BaseModel):
    text: str
    source: Optional[str] = None
    score: float = 0.0


class DecisionMemory(BaseModel):
    decision_type: str
    outcome: str
    confidence: float = 0.0
    timestamp: Optional[str] = None


class UserMemory(BaseModel):
    user_id: Optional[str] = None
    preferences: dict = Field(default_factory=dict)
    roles: list[str] = Field(default_factory=list)


class ContextPackage(BaseModel):
    question: str
    session_history: list[SessionMessage] = Field(default_factory=list)
    semantic_memories: list[SemanticMemory] = Field(default_factory=list)
    decision_memories: list[DecisionMemory] = Field(default_factory=list)
    user_memory: Optional[UserMemory] = None
    assembled_context: str = ""
