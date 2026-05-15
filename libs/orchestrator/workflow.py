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


class WorkflowOrchestrator:
    """
    Coordinates the end-to-end multi-agent workflow.
    """

    def __init__(self):
        self.intent_classifier = IntentClassifierAgent()
        self.retriever = RetrieverAgent()
        self.compliance = ComplianceAgent()
        self.summarizer = SummarizerAgent()
        self.router = RouterAgent()

    def run(self, context: AgentContext) -> WorkflowResult:
        # 1. Determine user intent
        intent = self.intent_classifier.run(context)

        # 2. Retrieve relevant chunks
        retrieval = self.retriever.run(context)

        # 3. Perform compliance checks
        compliance = self.compliance.run(retrieval)

        # 4. Generate grounded summary
        summary = self.summarizer.run(
            context,
            retrieval,
        )

        # 5. Decide next action
        routing = self.router.run(
            summary,
            compliance,
        )

        # 6. Return consolidated workflow result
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
