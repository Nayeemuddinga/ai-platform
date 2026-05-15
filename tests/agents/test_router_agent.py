from libs.agents.contracts import (
    ComplianceResult,
    SummaryResult,
)
from libs.agents.router_agent import RouterAgent


def test_router_returns_respond():
    agent = RouterAgent()

    summary = SummaryResult(
        answer="KYC requires proof of identity.",
        confidence=0.95,
    )

    compliance = ComplianceResult(
        approved=True,
        risk_level="low",
        notes="No issues.",
    )

    result = agent.run(summary, compliance)

    assert result.recommended_action == "respond"


def test_router_returns_human_review():
    agent = RouterAgent()

    summary = SummaryResult(
        answer="Potential sanctions issue.",
        confidence=0.95,
    )

    compliance = ComplianceResult(
        approved=False,
        risk_level="high",
        notes="Sanctions keyword detected.",
    )

    result = agent.run(summary, compliance)

    assert result.recommended_action == "human_review"


def test_router_returns_invoke_tool():
    agent = RouterAgent()

    summary = SummaryResult(
        answer="Uncertain answer.",
        confidence=0.25,
    )

    compliance = ComplianceResult(
        approved=True,
        risk_level="low",
        notes="No issues.",
    )

    result = agent.run(summary, compliance)

    assert result.recommended_action == "invoke_tool"
