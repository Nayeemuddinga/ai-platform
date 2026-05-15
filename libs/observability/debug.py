import logging
import time
import uuid
from contextlib import contextmanager

from libs.observability.metrics import STAGE_DURATION


logger = logging.getLogger("debug_tracer")


class DebugTracer:
    def __init__(self):
        self.request_id = uuid.uuid4().hex[:8]

    def log(self, stage: str, **fields):
        """
        Emit a structured event through the Python logging system.
        """
        logger.info(
            stage,
            extra={
                "request_id": self.request_id,
                "stage": stage,
                **fields,
            },
        )

    @contextmanager
    def timer(self, stage: str):
        """
        Measure and log execution time for a pipeline stage.
        """
        start = time.perf_counter()

        self.log(stage, status="started")

        try:
            yield
        finally:
            duration_seconds = (
                time.perf_counter() - start
            )

            #Prometheus histograms typically use seconds, but we can log milliseconds for better readability
            STAGE_DURATION.labels(stage=stage).observe(duration_seconds)

            #Structured log with duration in milliseconds
            
            self.log(
                stage,
                status="completed",
                duration_ms=round(duration_seconds * 1000.0, 2),
            )