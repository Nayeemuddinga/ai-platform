from libs.agents.base import BaseAgent
from libs.agents.contracts import (
    AgentContext,
    RetrievalResult,
)
from libs.retrieval.hybrid import HybridRetriever


class RetrieverAgent(BaseAgent):
    """
    Retrieves relevant document chunks and citations.
    """

    def __init__(self):
        self.retriever = HybridRetriever()

    def run(self, context: AgentContext) -> RetrievalResult:
        # Retrieve top document chunks
        chunks = self.retriever.hybrid_search(
            context.question,
            final_top_k=3,
        )

        # Extract citations when available
        citations = []

        for chunk in chunks:
            source = getattr(chunk, "source", None)

            if source:
                citations.append(source)

        # Use a strong default confidence when retrieval succeeds
        confidence = 0.85 if chunks else 0.0

        # Return structured retrieval result
        return RetrievalResult(
            chunks=chunks,
            citations=citations,
            confidence=confidence,
        )