from libs.agents.base import BaseAgent
from libs.agents.contracts import (
    AgentContext,
    RetrievalResult,
)
from libs.retrieval.hybrid import HybridRetriever
from libs.observability.agent_metrics import (
    AGENT_DURATION,
    AGENT_EXECUTIONS,
)


class RetrieverAgent(BaseAgent):
    """
    Retrieves relevant document chunks and citations.
    """

    def __init__(self):
        self.retriever = HybridRetriever()

    def run(self, context: AgentContext) -> RetrievalResult:
        AGENT_EXECUTIONS.labels(
            agent="retriever"
        ).inc()

        with AGENT_DURATION.labels(
            agent="retriever"
        ).time():
            chunks = self.retriever.hybrid_search(
                context.question,
                final_top_k=3,
            )

            citations = []

            for chunk in chunks:
                source = getattr(chunk, "source", None)

                if source:
                    citations.append(source)

            confidence = 0.85 if chunks else 0.0

            return RetrievalResult(
                chunks=chunks,
                citations=citations,
                confidence=confidence,
            )
