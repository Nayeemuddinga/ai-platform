from libs.orchestrator.trace_models import WorkflowTrace


def generate_mermaid(trace: WorkflowTrace) -> str:
    """
    Convert a WorkflowTrace into a Mermaid flowchart.
    """

    lines = [
        "flowchart TD"
    ]

    previous = "START"
    lines.append('    START["User Question"]')

    for index, agent in enumerate(trace.agents, 1):
        node = f"A{index}"

        label = (
            f"{agent.agent}\\n"
            f"{agent.duration_ms:.1f} ms\\n"
            f"{agent.output_summary or ''}"
        )

        lines.append(
            f'    {node}["{label}"]'
        )
        lines.append(
            f"    {previous} --> {node}"
        )

        previous = node

    lines.append(
        f'    END["{trace.final_action}\\n'
        f'confidence={trace.confidence:.2f}\\n'
        f'risk={trace.risk_level}"]'
    )
    lines.append(
        f"    {previous} --> END"
    )

    return "\n".join(lines)
