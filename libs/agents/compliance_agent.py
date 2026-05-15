from libs.agents.base import BaseAgent
from libs.agents.contracts import (
    ComplianceResult,
    RetrievalResult,
)
from libs.observability.agent_metrics import (
    AGENT_DURATION,
    AGENT_EXECUTIONS,
)


class ComplianceAgent(BaseAgent):
    """
    Performs lightweight policy and risk checks on retrieved content.
    """

    def run(
        self,
        retrieval: RetrievalResult,
    ) -> ComplianceResult:
        AGENT_EXECUTIONS.labels(
            agent="compliance"
        ).inc()

        with AGENT_DURATION.labels(
            agent="compliance"
        ).time():
            combined_text = " ".join(
                str(chunk)
                for chunk in retrieval.chunks
            ).lower()

            high_risk_keywords = [
                "fraud",
                "money laundering",
                "terrorist financing",
                "sanctions",
            ]

            for keyword in high_risk_keywords:
                if keyword in combined_text:
                    return ComplianceResult(
                        approved=False,
                        risk_level="high",
                        notes=f"Detected keyword: {keyword}",
                    )

            return ComplianceResult(
                approved=True,
                risk_level="low",
                notes=(
                    "No significant compliance "
                    "risks detected."
                ),
            )
