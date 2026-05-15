from prometheus_client import Counter, Histogram


# Number of times each agent executes
AGENT_EXECUTIONS = Counter(
    "agent_executions_total",
    "Total number of agent executions",
    ["agent"],
)

# Execution time per agent
AGENT_DURATION = Histogram(
    "agent_duration_seconds",
    "Execution time for each agent",
    ["agent"],
)

# Router decision counts
ROUTER_DECISIONS = Counter(
    "router_decisions_total",
    "Number of router decisions",
    ["action"],
)

# End-to-end workflow duration
WORKFLOW_DURATION = Histogram(
    "workflow_duration_seconds",
    "Total execution time of the multi-agent workflow",
)
