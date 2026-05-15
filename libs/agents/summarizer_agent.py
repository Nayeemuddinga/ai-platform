from libs.agents.base import BaseAgent
from libs.agents.contracts import (
    AgentContext,
    RetrievalResult,
    SummaryResult,
)
from libs.prompting.factory import create_llm_client
from libs.prompting.template import build_prompt
from libs.observability.agent_metrics import (
    AGENT_DURATION,
    AGENT_EXECUTIONS,
)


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
        AGENT_EXECUTIONS.labels(
            agent="summarizer"
        ).inc()

        with AGENT_DURATION.labels(
            agent="summarizer"
        ).time():
            prompt = build_prompt(
                context.question,
                retrieval.chunks,
            )

            answer = self.llm.generate(prompt)

            return SummaryResult(
                answer=answer,
                confidence=retrieval.confidence,
            )
