from libs.agents.base import BaseAgent
from libs.agents.contracts import (
    ComplianceResult,
    RouterResult,
    SummaryResult,
)
from libs.observability.agent_metrics import (
    AGENT_DURATION,
    AGENT_EXECUTIONS,
    ROUTER_DECISIONS,
)


class RouterAgent(BaseAgent):
    """
    Determines the next workflow action.
    """

    def run(
        self,
        summary: SummaryResult,
        compliance: ComplianceResult,
    ) -> RouterResult:
        AGENT_EXECUTIONS.labels(
            agent="router"
        ).inc()

        with AGENT_DURATION.labels(
            agent="router"
        ).time():
            # Human review for rejected content
            if not compliance.approved:
                ROUTER_DECISIONS.labels(
                    action="human_review"
                ).inc()

                return RouterResult(
                    recommended_action="human_review",
                    confidence=0.99,
                )

            # Normal response for sufficiently confident summaries
            if summary.confidence >= 0.50:
                ROUTER_DECISIONS.labels(
                    action="respond"
                ).inc()

                return RouterResult(
                    recommended_action="respond",
                    confidence=summary.confidence,
                )

            # Low-confidence fallback
            ROUTER_DECISIONS.labels(
                action="invoke_tool"
            ).inc()

            return RouterResult(
                recommended_action="invoke_tool",
                confidence=summary.confidence,
            )
