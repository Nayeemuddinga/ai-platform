from libs.agents.base import BaseAgent
from libs.agents.contracts import (
    ComplianceResult,
    RouterResult,
    SummaryResult,
)


class RouterAgent(BaseAgent):
    """
    Determines the next workflow action based on:
    - compliance approval status
    - summary confidence
    """

    def run(
        self,
        summary: SummaryResult,
        compliance: ComplianceResult,
    ) -> RouterResult:
        # High-risk or rejected content requires human review
        if not compliance.approved:
            return RouterResult(
                recommended_action="human_review",
                confidence=0.99,
            )

        # Sufficient confidence allows immediate response
        if summary.confidence >= 0.50:
            return RouterResult(
                recommended_action="respond",
                confidence=summary.confidence,
            )

        # Low-confidence responses may invoke tools or fallback logic
        return RouterResult(
            recommended_action="invoke_tool",
            confidence=summary.confidence,
        )
