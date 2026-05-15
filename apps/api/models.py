from typing import Optional


class AskResponse(BaseModel):
    request_id: str
    question: str
    answer: str
    cached: bool = False

    # Multi-agent metadata
    recommended_action: Optional[str] = None
    confidence: Optional[float] = None
    risk_level: Optional[str] = None
    citations: list[str] = []