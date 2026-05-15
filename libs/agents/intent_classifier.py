from libs.agents.base import BaseAgent
from libs.agents.contracts import (
    AgentContext,
    IntentResult,
)
from libs.observability.agent_metrics import (
    AGENT_DURATION,
    AGENT_EXECUTIONS,
)


class IntentClassifierAgent(BaseAgent):
    """
    Determines the user's intent based on the question.
    """

    def run(self, context: AgentContext) -> IntentResult:
        AGENT_EXECUTIONS.labels(
            agent="intent_classifier"
        ).inc()

        with AGENT_DURATION.labels(
            agent="intent_classifier"
        ).time():
            question = context.question.lower()

            if any(
                keyword in question
                for keyword in [
                    "approve",
                    "approval",
                    "reject",
                    "loan",
                    "sanction",
                ]
            ):
                return IntentResult(
                    intent="approval_request",
                    confidence=0.92,
                )

            if any(
                keyword in question
                for keyword in [
                    "policy",
                    "kyc",
                    "compliance",
                    "regulation",
                    "guideline",
                ]
            ):
                return IntentResult(
                    intent="policy_lookup",
                    confidence=0.95,
                )

            return IntentResult(
                intent="general_question",
                confidence=0.70,
            )
