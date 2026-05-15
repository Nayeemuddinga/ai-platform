import time
from contextlib import contextmanager

from libs.orchestrator.trace_models import (
    AgentTrace,
    WorkflowTrace,
)


class WorkflowTracer:
    """
    Captures per-agent execution details for diagnostics
    and visualization.
    """

    def __init__(
        self,
        request_id: str,
        question: str,
    ):
        self.trace = WorkflowTrace(
            request_id=request_id,
            question=question,
        )

    @contextmanager
    def span(
        self,
        agent: str,
        input_summary: str | None = None,
    ):
        start = time.perf_counter()

        agent_trace = AgentTrace(
            agent=agent,
            duration_ms=0.0,
            input_summary=input_summary,
        )

        try:
            yield agent_trace
        finally:
            agent_trace.duration_ms = (
                (time.perf_counter() - start) * 1000
            )
            self.trace.agents.append(agent_trace)

    def finalize(
        self,
        final_action: str,
        confidence: float,
        risk_level: str,
    ) -> WorkflowTrace:
        self.trace.final_action = final_action
        self.trace.confidence = confidence
        self.trace.risk_level = risk_level

        self.trace.total_duration_ms = sum(
            agent.duration_ms
            for agent in self.trace.agents
        )

        return self.trace
