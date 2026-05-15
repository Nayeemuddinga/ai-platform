from libs.agents import AgentContext
from libs.agents.contracts import RetrievalResult
from libs.agents.summarizer_agent import SummarizerAgent


def test_summarizer_generates_answer():
    agent = SummarizerAgent()

    retrieval = RetrievalResult(
        chunks=[
            {
                "source": "policy.md",
                "chunk_id": 1,
                "text": (
                    "KYC requires proof of identity "
                    "and address."
                ),
            }
        ],
        citations=["policy.md"],
        confidence=0.95,
    )

    context = AgentContext(
        request_id="test-summary",
        question="What is required for KYC?",
    )

    result = agent.run(
        context,
        retrieval,
    )

    assert isinstance(result.answer, str)
    assert len(result.answer) > 0
    assert result.confidence == 0.95
