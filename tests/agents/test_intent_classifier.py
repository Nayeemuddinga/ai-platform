from libs.agents import AgentContext
from libs.agents.intent_classifier import (
    IntentClassifierAgent,
)


def test_policy_lookup_intent():
    agent = IntentClassifierAgent()

    result = agent.run(
        AgentContext(
            request_id="test1",
            question="What is required for KYC?",
        )
    )

    assert result.intent == "policy_lookup"
    assert result.confidence > 0.9


def test_approval_request_intent():
    agent = IntentClassifierAgent()

    result = agent.run(
        AgentContext(
            request_id="test2",
            question="Approve this loan application.",
        )
    )

    assert result.intent == "approval_request"
    assert result.confidence > 0.9


def test_general_question_intent():
    agent = IntentClassifierAgent()

    result = agent.run(
        AgentContext(
            request_id="test3",
            question="Who is Nayeemuddin?",
        )
    )

    assert result.intent == "general_question"
    assert result.confidence == 0.70