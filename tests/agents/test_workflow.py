from libs.agents import AgentContext
from libs.orchestrator.workflow import (
    WorkflowOrchestrator,
)


def test_workflow_returns_final_answer():
    orchestrator = WorkflowOrchestrator()

    context = AgentContext(
        request_id="workflow-test",
        question="What is required for KYC?",
    )

    result = orchestrator.run(context)

    assert result.request_id == "workflow-test"
    assert isinstance(result.final_answer, str)
    assert len(result.final_answer) > 0
    assert result.recommended_action in [
        "respond",
        "invoke_tool",
        "human_review",
    ]
    assert result.risk_level in [
        "low",
        "medium",
        "high",
    ]
    assert isinstance(result.citations, list)
