import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from pydantic import BaseModel
import requests

from libs.config import settings
from libs.cache.cache import Cache
from libs.prompting.factory import create_llm_client
from libs.prompting.template import build_prompt
from libs.reranking.reranker import Reranker
from libs.retrieval.hybrid import HybridRetriever
from libs.observability.debug import DebugTracer
from libs.observability.logging_config import configure_logging
from libs.orchestrator import WorkflowOrchestrator
from libs.agents import AgentContext

from libs.observability.metrics import (
    REQUEST_COUNT,
    REQUEST_LATENCY,
    CACHE_HITS,
    CACHE_MISSES,
)


# -------------------------------------------------------------------
# Request / Response Models
# -------------------------------------------------------------------

class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    request_id: str
    question: str
    answer: str
    cached: bool


# -------------------------------------------------------------------
# Dependency Providers
# -------------------------------------------------------------------

def get_cache(request: Request):
    return request.app.state.cache


def get_retriever(request: Request):
    return request.app.state.retriever


def get_reranker(request: Request):
    return request.app.state.reranker


def get_llm(request: Request):
    return request.app.state.llm

def get_workflow(request: Request):
    return request.app.state.workflow


# -------------------------------------------------------------------
# Lifespan Handler
# -------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging(settings.log_level)

    tracer = DebugTracer()

    print("Initializing Cache...", flush=True)
    app.state.cache = Cache()

    print("Initializing Hybrid Retriever...", flush=True)
    app.state.retriever = HybridRetriever()

    print("Initializing Reranker...", flush=True)
    app.state.reranker = Reranker()

    print("Initializing LLM Client...", flush=True)
    app.state.llm = create_llm_client()

    print("Initializing Workflow Orchestrator...", flush=True)
    app.state.workflow = WorkflowOrchestrator()

    tracer.log(
        "application_startup",
        environment={
            "generation_provider": settings.generation_provider,
            "gemini_model": settings.gemini_model,
            "ollama_host": settings.ollama_host,
            "model_name": app.state.llm.model_name,
            "redis_host": settings.redis_host,
            "redis_port": settings.redis_port,
            "postgres_host": settings.postgres_host,
            "postgres_port": settings.postgres_port,
            "weaviate_host": settings.weaviate_host,
            "weaviate_port": settings.weaviate_port,
            "ollama_timeout_seconds": settings.ollama_timeout_seconds,
            "ollama_failure_threshold": settings.ollama_failure_threshold,
            "ollama_cooldown_seconds": settings.ollama_cooldown_seconds,
        },
    )

    tracer.log("startup_completed")

    yield

    tracer.log("application_shutdown")

    try:
        app.state.retriever.client.close()
        tracer.log("weaviate_connection_closed")
    except Exception as e:
        tracer.log(
            "weaviate_connection_close_failed",
            error=str(e),
        )

    tracer.log("shutdown_completed")


# -------------------------------------------------------------------
# Application Factory
# -------------------------------------------------------------------

def create_app() -> FastAPI:
    app = FastAPI(
        title="Enterprise AI Platform",
        version="1.0.0",
        lifespan=lifespan,
    )

    # Root Endpoint
    @app.get("/")
    def root():
        return {"status": "ok"}

    # Health Endpoint
    @app.get("/health")
    def health():
        status = {
            "api": "ok",
            "environment": {
                "generation_provider": settings.generation_provider,
                "ollama_host": settings.ollama_host,
                "gemini_model": settings.gemini_model,
                "model_name": getattr(
                    app.state.llm,
                    "model_name",
                    "unknown",
                ),
            },
            "dependencies": {},
        }

        # Redis
        try:
            app.state.cache.client.ping()
            status["dependencies"]["redis"] = "ok"
        except Exception as e:
            status["dependencies"]["redis"] = f"error: {e}"

        # Weaviate
        try:
            app.state.retriever.client.is_ready()
            status["dependencies"]["weaviate"] = "ok"
        except Exception as e:
            status["dependencies"]["weaviate"] = f"error: {e}"

        # LLM Provider
        try:
            provider = settings.generation_provider.lower()

            if provider == "ollama":
                response = requests.get(
                    f"{settings.ollama_host}/api/tags",
                    timeout=5,
                )
                response.raise_for_status()

            elif provider == "gemini":
                if not settings.gemini_api_key:
                    raise ValueError(
                        "GEMINI_API_KEY is not configured."
                    )

            else:
                raise ValueError(
                    f"Unsupported generation provider: {provider}"
                )

            status["dependencies"][provider] = "ok"

        except Exception as e:
            status["dependencies"][provider] = f"error: {e}"

        return status

    # Metrics Endpoint
    @app.get("/metrics")
    def metrics():
        return Response(
            content=generate_latest(),
            media_type=CONTENT_TYPE_LATEST,
        )

    # Ask Endpoint
    @app.post("/ask", response_model=AskResponse)
    def ask(
        payload: AskRequest,
        cache=Depends(get_cache),
        retriever=Depends(get_retriever),
        reranker=Depends(get_reranker),
        llm=Depends(get_llm),
        workflow=Depends(get_workflow),
    ):
        tracer = DebugTracer()
        question = payload.question.strip()
        request_start = time.perf_counter()

        #Multi-agent workflow execution
        if settings.use_multi_agent:
            tracer = DebugTracer()
            tracer.log("multi_agent_workflow_started", question=question)

            context = AgentContext(
                request_id=tracer.request_id,
                question=question,
            )

            result = workflow.run(context)

            tracer.log(
                "multi_agent_workflow_completed",
                recommended_action=result.recommended_action,
                confidence=result.confidence,
                risk_level=result.risk_level,
            )

            REQUEST_COUNT.labels(
                endpoint="/ask",
                status="success",
            ).inc()

            REQUEST_LATENCY.labels(
                endpoint="/ask",
            ).observe(
                time.perf_counter() - request_start
            )

            return AskResponse(
                request_id=result.request_id,
                question=question,
                answer=result.final_answer or "",
                cached=False,
                recommended_action=result.recommended_action,
                confidence=result.confidence,
                risk_level=result.risk_level,
                citations=result.citations,
            )

        try:
            tracer.log("request_received", question=question)

            with tracer.timer("cache_lookup"):
                cached_answer = cache.get(question)

            if cached_answer:
                tracer.log("cache_hit")
                CACHE_HITS.inc()

                REQUEST_COUNT.labels(
                    endpoint="/ask",
                    status="cache_hit",
                ).inc()

                REQUEST_LATENCY.labels(
                    endpoint="/ask",
                ).observe(
                    time.perf_counter() - request_start
                )

                return AskResponse(
                    request_id=tracer.request_id,
                    question=question,
                    answer=cached_answer,
                    cached=True,
                )

            tracer.log("cache_miss")
            CACHE_MISSES.inc()

            with tracer.timer("hybrid_retrieval"):
                candidates = retriever.hybrid_search(
                    question,
                    final_top_k=10,
                )

            tracer.log(
                "retrieval_completed",
                candidates=len(candidates),
            )

            with tracer.timer("reranking"):
                top_chunks = reranker.rerank(
                    question,
                    candidates,
                    top_k=3,
                )

            tracer.log(
                "reranking_completed",
                selected_chunks=len(top_chunks),
            )

            with tracer.timer("prompt_build"):
                prompt = build_prompt(
                    question,
                    top_chunks,
                )

            tracer.log(
                "prompt_built",
                prompt_length=len(prompt),
            )

            with tracer.timer("llm_generation"):
                answer = llm.generate(prompt)

            tracer.log(
                "generation_completed",
                answer_length=len(answer),
            )

            with tracer.timer("cache_write"):
                cache.set(question, answer)

            tracer.log("request_completed")

            REQUEST_COUNT.labels(
                endpoint="/ask",
                status="success",
            ).inc()

            REQUEST_LATENCY.labels(
                endpoint="/ask",
            ).observe(
                time.perf_counter() - request_start
            )

            return AskResponse(
                request_id=tracer.request_id,
                question=question,
                answer=answer,
                cached=False,
            )

        except Exception as e:
            tracer.log(
                "request_failed",
                error_type=type(e).__name__,
                error=str(e),
            )

            REQUEST_COUNT.labels(
                endpoint="/ask",
                status="error",
            ).inc()

            REQUEST_LATENCY.labels(
                endpoint="/ask",
            ).observe(
                time.perf_counter() - request_start
            )

            return JSONResponse(
                status_code=500,
                content={
                    "request_id": tracer.request_id,
                    "error": {
                        "type": type(e).__name__,
                        "message": str(e),
                    },
                },
            )

    return app


# -------------------------------------------------------------------
# ASGI Application
# -------------------------------------------------------------------

app = create_app()


@app.get("/trace")
def get_trace(
    workflow=Depends(get_workflow),
):
    """
    Return the most recent workflow execution trace.
    """

    if workflow.last_trace is None:
        return {
            "message": "No workflow trace available yet."
        }

    return workflow.last_trace.model_dump()


@app.get("/trace/mermaid")
def get_trace_mermaid(
    workflow=Depends(get_workflow),
):
    """
    Return the most recent workflow trace as Mermaid text.
    """

    if workflow.last_trace is None:
        return {
            "message": "No workflow trace available yet."
        }

    from libs.orchestrator import generate_mermaid

    return {
        "mermaid": generate_mermaid(
            workflow.last_trace
        )
    }
