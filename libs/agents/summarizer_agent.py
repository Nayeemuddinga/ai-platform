from libs.agents.base import BaseAgent
from libs.agents.contracts import (
    AgentContext,
    RetrievalResult,
    SummaryResult,
)
from libs.prompting.factory import create_llm_client
from libs.prompting.template import build_prompt


class SummarizerAgent(BaseAgent):
    """
    Generates a final answer from retrieved chunks.
    """

    def __init__(self):
        self.llm = create_llm_client()

    def run(
        self,
        context: AgentContext,
        retrieval: RetrievalResult,
    ) -> SummaryResult:
        prompt = build_prompt(
            context.question,
            retrieval.chunks,
        )

        answer = self.llm.generate(prompt)

        return SummaryResult(
            answer=answer,
            confidence=retrieval.confidence,
        )