from libs.agents import AgentContext
from libs.agents.retriever_agent import RetrieverAgent


def test_retriever_returns_chunks():
    agent = RetrieverAgent()

    result = agent.run(
        AgentContext(
            request_id="test-retrieval",
            question="What is zoo in the context of databases?",
        )
    )

    assert len(result.chunks) > 0
    assert isinstance(result.chunks, list)
    assert isinstance(result.citations, list)