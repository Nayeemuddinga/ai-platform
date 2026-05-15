from libs.agents.base import BaseAgent
from libs.agents.contracts import (
    AgentContext,
    RetrievalResult,
)
from libs.retrieval.hybrid import HybridRetriever


class RetrieverAgent(BaseAgent):
    """
    Wraps the existing HybridRetriever and returns a typed
    RetrievalResult using the project's RetrievedChunk model.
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

        # Estimate confidence from the top score if available
        confidence = 0.0

        if chunks:
            top_score = getattr(chunks[0], "score", 0.0)

            try:
                confidence = float(top_score)
            except Exception:
                confidence = 0.0

        # IMPORTANT:
        # Return raw chunk objects, not strings, because
        # RetrievalResult.chunks expects List[RetrievedChunk].
        return RetrievalResult(
            chunks=chunks,
            citations=citations,
            confidence=confidence,
        )
