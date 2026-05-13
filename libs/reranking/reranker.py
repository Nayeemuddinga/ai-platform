from typing import List, Dict

from sentence_transformers import CrossEncoder

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"


class Reranker:
    def __init__(self):
        print(f"Loading reranker model: {MODEL_NAME}")
        self.model = CrossEncoder(MODEL_NAME)

    def rerank(
        self,
        query: str,
        candidates: List[Dict],
        top_k: int = 5,
    ) -> List[Dict]:
        """
        Score each (query, chunk) pair and return the top_k results.
        """
        if not candidates:
            return []

        # Build input pairs for the cross-encoder
        pairs = [
            (query, candidate["text"])
            for candidate in candidates
        ]

        # Predict relevance scores
        scores = self.model.predict(pairs)

        # Attach scores to candidate copies
        ranked = []
        for candidate, score in zip(candidates, scores):
            item = dict(candidate)
            item["rerank_score"] = float(score)
            ranked.append(item)

        # Sort by rerank score descending
        ranked.sort(
            key=lambda x: x["rerank_score"],
            reverse=True,
        )

        return ranked[:top_k]


def main():
    # Simple standalone demonstration
    query = "What are KYC requirements for NRI accounts?"

    candidates = [
        {
            "chunk_id": "1",
            "source": "kyc_policy.docx",
            "text": "Know Your Customer procedures require proof of identity and address."
        },
        {
            "chunk_id": "2",
            "source": "nri_onboarding.md",
            "text": "Non-resident applicants must provide passport, visa, and overseas address proof."
        },
    ]

    reranker = Reranker()
    results = reranker.rerank(query, candidates)

    for i, result in enumerate(results, 1):
        print(f"{i}. {result['source']} (score={result['rerank_score']:.4f})")
        print(result["text"])
        print("-" * 80)


if __name__ == "__main__":
    main()