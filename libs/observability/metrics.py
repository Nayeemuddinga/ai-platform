from prometheus_client import (
    Counter,
    Histogram,
)

# Total API requests
REQUEST_COUNT = Counter(
    "api_requests_total",
    "Total number of API requests",
    ["endpoint", "status"],
)

# Request latency
REQUEST_LATENCY = Histogram(
    "api_request_latency_seconds",
    "API request latency in seconds",
    ["endpoint"],
)

# Cache hits and misses
CACHE_HITS = Counter(
    "cache_hits_total",
    "Number of cache hits",
)

CACHE_MISSES = Counter(
    "cache_misses_total",
    "Number of cache misses",
)

# Ollama failures
OLLAMA_FAILURES = Counter(
    "ollama_failures_total",
    "Number of Ollama request failures",
)

# Pipeline stage durations
STAGE_DURATION = Histogram(
    "pipeline_stage_duration_seconds",
    "Duration of each pipeline stage",
    ["stage"],
)