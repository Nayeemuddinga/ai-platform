from fastapi import FastAPI
from pydantic import BaseModel

from libs.cache.cache import Cache
from libs.prompting.ollama_client import OllamaClient
from libs.prompting.template import build_prompt
from libs.reranking.reranker import Reranker
from libs.retrieval.hybrid import HybridRetriever


app = FastAPI(
    title="Enterprise AI Platform",
    version="1.0.0",
)

cache = Cache()
retriever = HybridRetriever()
reranker = Reranker()
llm = OllamaClient()


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    question: str
    answer: str
    cached: bool


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    question = request.question.strip()

    # 1. Check cache
    cached_answer = cache.get(question)
    if cached_answer:
        return AskResponse(
            question=question,
            answer=cached_answer,
            cached=True,
        )

    # 2. Retrieve candidates
    candidates = retriever.hybrid_search(
        question,
        final_top_k=10,
    )

    # 3. Re-rank
    top_chunks = reranker.rerank(
        question,
        candidates,
        top_k=5,
    )

    # 4. Build prompt
    prompt = build_prompt(
        question,
        top_chunks,
    )

    # 5. Generate answer
    answer = llm.generate(prompt)

    # 6. Store in cache
    cache.set(question, answer)

    return AskResponse(
        question=question,
        answer=answer,
        cached=False,
    )