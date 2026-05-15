from libs.agents import (
    AgentContext,
    WorkflowResult,
)
from libs.agents.intent_classifier import (
    IntentClassifierAgent,
)
from libs.agents.retriever_agent import (
    RetrieverAgent,
)
from libs.agents.compliance_agent import (
    ComplianceAgent,
)
from libs.agents.summarizer_agent import (
    SummarizerAgent,
)
from libs.agents.router_agent import (
    RouterAgent,
)
from libs.observability.agent_metrics import (
    WORKFLOW_DURATION,
)


class WorkflowOrchestrator:
    """
    Coordinates the end-to-end multi-agent workflow.
    """

    def __init__(self):
        self.intent_classifier = (
            IntentClassifierAgent()
        )
        self.retriever = RetrieverAgent()
        self.compliance = ComplianceAgent()
        self.summarizer = SummarizerAgent()
        self.router = RouterAgent()

    def run(
        self,
        context: AgentContext,
    ) -> WorkflowResult:
        with WORKFLOW_DURATION.time():
            # 1. Intent classification
            _intent = self.intent_classifier.run(
                context
            )

            # 2. Retrieval
            retrieval = self.retriever.run(
                context
            )

            # 3. Compliance review
            compliance = self.compliance.run(
                retrieval
            )

            # 4. Summarization
            summary = self.summarizer.run(
                context,
                retrieval,
            )

            # 5. Routing
            routing = self.router.run(
                summary,
                compliance,
            )

            # 6. Consolidated result
            return WorkflowResult(
                request_id=context.request_id,
                final_answer=summary.answer,
                recommended_action=(
                    routing.recommended_action
                ),
                confidence=summary.confidence,
                risk_level=compliance.risk_level,
                citations=retrieval.citations,
            )
