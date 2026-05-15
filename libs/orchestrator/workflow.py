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
from libs.orchestrator.tracer import (
    WorkflowTracer,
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

        # Stores the most recent execution trace
        self.last_trace = None

    def run(
        self,
        context: AgentContext,
    ) -> WorkflowResult:
        with WORKFLOW_DURATION.time():
            tracer = WorkflowTracer(
                request_id=context.request_id,
                question=context.question,
            )

            # 1. Intent classification
            with tracer.span(
                "intent_classifier",
                context.question,
            ) as span:
                intent = self.intent_classifier.run(
                    context
                )
                span.output_summary = (
                    intent.intent
                )

            # 2. Retrieval
            with tracer.span(
                "retriever",
                context.question,
            ) as span:
                retrieval = self.retriever.run(
                    context
                )
                span.output_summary = (
                    f"{len(retrieval.chunks)} chunks"
                )
                span.metadata = {
                    "citations": retrieval.citations,
                    "confidence": retrieval.confidence,
                }

            # 3. Compliance
            with tracer.span(
                "compliance",
            ) as span:
                compliance = self.compliance.run(
                    retrieval
                )
                span.output_summary = (
                    compliance.risk_level
                )

            # 4. Summarization
            with tracer.span(
                "summarizer",
            ) as span:
                summary = self.summarizer.run(
                    context,
                    retrieval,
                )
                span.output_summary = (
                    f"{len(summary.answer)} chars"
                )

            # 5. Routing
            with tracer.span(
                "router",
            ) as span:
                routing = self.router.run(
                    summary,
                    compliance,
                )
                span.output_summary = (
                    routing.recommended_action
                )

            # Save detailed trace
            self.last_trace = tracer.finalize(
                final_action=(
                    routing.recommended_action
                ),
                confidence=summary.confidence,
                risk_level=compliance.risk_level,
            )

            # Return standard result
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
