import time
from contextlib import asynccontextmanager


from fastapi import FastAPI, Request, Depends
from fastapi.responses import JSONResponse, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from pydantic import BaseModel
import requests

from libs.config import settings
from libs.cache.cache import Cache
from libs.prompting.ollama_client import OllamaClient
from libs.prompting.template import build_prompt
from libs.reranking.reranker import Reranker
from libs.retrieval.hybrid import HybridRetriever
from libs.observability.debug import DebugTracer
from libs.observability.logging_config import configure_logging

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


# -------------------------------------------------------------------
# Lifespan Handler
# -------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
     # Configure logging first
    configure_logging(settings.log_level)

    tracer = DebugTracer()

    # Startup
    print("Initializing Cache...", flush=True)
    app.state.cache = Cache()

    print("Initializing Hybrid Retriever...", flush=True)
    app.state.retriever = HybridRetriever()

    print("Initializing Reranker...", flush=True)
    app.state.reranker = Reranker()

    print("Initializing Ollama Client...", flush=True)
    app.state.llm = OllamaClient()

    tracer.log(
        "application_startup",
        environment={
            "ollama_host": settings.ollama_host,
            "model_name": settings.ollama_model,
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

    # Shutdown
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

    # ---------------------------------------------------------------
    # Root Endpoint
    # ---------------------------------------------------------------

    @app.get("/")
    def root():
        return {"status": "ok"}

    # ---------------------------------------------------------------
    # Health Endpoint
    # ---------------------------------------------------------------

    @app.get("/health")
    def health(
        cache=Depends(get_cache),
        retriever=Depends(get_retriever),
        llm=Depends(get_llm),
    ):
        status = {
            "api": "ok",
            "environment": {
                "ollama_host": settings.ollama_host,
                "model_name": llm.model_name,
            },
            "dependencies": {},
        }

        # Redis
        try:
            cache.client.ping()
            status["dependencies"]["redis"] = "ok"
        except Exception as e:
            status["dependencies"]["redis"] = f"error: {e}"

        # Weaviate
        try:
            retriever.client.is_ready()
            status["dependencies"]["weaviate"] = "ok"
        except Exception as e:
            status["dependencies"]["weaviate"] = f"error: {e}"

        # Ollama
        try:
            response = requests.get(
                f"{settings.ollama_host}/api/tags",
                timeout=5,
            )
            response.raise_for_status()
            status["dependencies"]["ollama"] = "ok"
        except Exception as e:
            status["dependencies"]["ollama"] = f"error: {e}"

        return status
    
        # ---------------------------------------------------------------
    # Metrics Endpoint
    # ---------------------------------------------------------------

    @app.get("/metrics")
    def metrics():
        return Response(
            content=generate_latest(),
            media_type=CONTENT_TYPE_LATEST,
        )
    

    # ---------------------------------------------------------------
    # Ask Endpoint
    # ---------------------------------------------------------------

    @app.post("/ask", response_model=AskResponse)
    def ask(
        payload: AskRequest,
        cache=Depends(get_cache),
        retriever=Depends(get_retriever),
        reranker=Depends(get_reranker),
        llm=Depends(get_llm),
    ):
        tracer = DebugTracer()
        question = payload.question.strip()
        request_start = time.perf_counter()

        try:
            tracer.log(
                "request_received",
                question=question,
            )

            # Cache Lookup
            with tracer.timer("cache_lookup"):
                cached_answer = cache.get(question)

            if cached_answer:
                tracer.log("cache_hit")

                CACHE_HITS.inc()

                REQUEST_COUNT.labels(endpoint="/ask", status="cache_hit").inc()

                REQUEST_LATENCY.labels(endpoint="/ask").observe(
                    time.perf_counter() - request_start)

                

                return AskResponse(
                    request_id=tracer.request_id,
                    question=question,
                    answer=cached_answer,
                    cached=True,
                )

               

            tracer.log("cache_miss")

            CACHE_MISSES.inc()

            # Retrieval
            with tracer.timer("hybrid_retrieval"):
                candidates = retriever.hybrid_search(
                    question,
                    final_top_k=10,
                )

            tracer.log(
                "retrieval_completed",
                candidates=len(candidates),
            )

            # Reranking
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

            # Prompt Build
            with tracer.timer("prompt_build"):
                prompt = build_prompt(
                    question,
                    top_chunks,
                )

            tracer.log(
                "prompt_built",
                prompt_length=len(prompt),
            )

            # Generation
            with tracer.timer("ollama_generation"):
                answer = llm.generate(prompt)

            tracer.log(
                "generation_completed",
                answer_length=len(answer),
            )

            # Cache Write
            with tracer.timer("cache_write"):
                cache.set(question, answer)

            tracer.log("request_completed")

            # Prometheus metrics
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

            #Prometheus metrics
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