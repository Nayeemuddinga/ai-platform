from libs.agents.compliance_agent import ComplianceAgent
from libs.agents.contracts import RetrievalResult


def test_low_risk_content():
    agent = ComplianceAgent()

    retrieval = RetrievalResult(
        chunks=[
            "KYC requires proof of identity and address."
        ],
        citations=[],
        confidence=0.95,
    )

    result = agent.run(retrieval)

    assert result.approved is True
    assert result.risk_level == "low"


def test_high_risk_content():
    agent = ComplianceAgent()

    retrieval = RetrievalResult(
        chunks=[
            "This transaction may involve money laundering."
        ],
        citations=[],
        confidence=0.95,
    )

    result = agent.run(retrieval)

    assert result.approved is False
    assert result.risk_level == "high"