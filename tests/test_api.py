from fastapi.testclient import TestClient

from apps.api.main import (
    app,
    get_cache,
    get_retriever,
    get_reranker,
    get_llm,
)


# ---------------------------------------------------------------
# Mock Implementations
# ---------------------------------------------------------------

class MockCache:
    def get(self, key):
        return None

    def set(self, key, value):
        pass


class MockRetriever:
    def hybrid_search(self, question, final_top_k=10):
        return [
            {
                "text": "KYC requires proof of identity and address."
            }
        ]


class MockReranker:
    def rerank(self, question, candidates, top_k=3):
        return candidates[:top_k]


class MockLLM:
    def generate(self, prompt):
        return "KYC requires proof of identity and address."


# ---------------------------------------------------------------
# Apply Dependency Overrides
# ---------------------------------------------------------------

app.dependency_overrides[get_cache] = lambda: MockCache()
app.dependency_overrides[get_retriever] = lambda: MockRetriever()
app.dependency_overrides[get_reranker] = lambda: MockReranker()
app.dependency_overrides[get_llm] = lambda: MockLLM()


client = TestClient(app)


# ---------------------------------------------------------------
# Tests
# ---------------------------------------------------------------

def test_ask_endpoint():
    response = client.post(
        "/ask",
        json={"question": "What is required for KYC?"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == "What is required for KYC?"
    assert (
        data["answer"]
        == "KYC requires proof of identity and address."
    )
    assert data["cached"] is False