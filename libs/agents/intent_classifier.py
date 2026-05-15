from libs.agents.base import BaseAgent
from libs.agents.contracts import (
    AgentContext,
    IntentResult,
)


class IntentClassifierAgent(BaseAgent):
    """
    Determines the user's intent based on the question.
    This is a simple rule-based implementation that can later
    be replaced with an LLM or classifier model.
    """

    def run(self, context: AgentContext) -> IntentResult:
        question = context.question.lower()

        # Approval / decision workflows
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

        # Policy and compliance lookup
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

        # Default fallback
        return IntentResult(
            intent="general_question",
            confidence=0.70,
        )