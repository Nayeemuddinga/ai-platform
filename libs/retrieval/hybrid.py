from pathlib import Path
import pickle
from typing import List, Dict

from rank_bm25 import BM25Okapi
import weaviate
from sentence_transformers import SentenceTransformer

from weaviate.classes.query import MetadataQuery

BM25_FILE = Path("data/processed/bm25_index.pkl")
CLASS_NAME = "DocumentChunk"
MODEL_NAME = "BAAI/bge-small-en-v1.5"


def tokenize(text: str) -> List[str]:
    return text.lower().split()


class HybridRetriever:
    def __init__(self):
        # Load embedding model
        print("Loading embedding model...")
        self.model = SentenceTransformer(MODEL_NAME)

        # Connect to Weaviate
        print("Connecting to Weaviate...")
        self.client = weaviate.connect_to_local(
            host="localhost",
            port=8080,
            grpc_port=50051,
        )

        # Access collection
        self.collection = self.client.collections.get(CLASS_NAME)

        # Load BM25 index
        print("Loading BM25 index...")
        with BM25_FILE.open("rb") as f:
            data = pickle.load(f)

        self.bm25: BM25Okapi = data["bm25"]
        self.chunks: List[Dict] = data["chunks"]

    def embed_query(self, query: str) -> List[float]:
        return self.model.encode(
            query,
            normalize_embeddings=True
        ).tolist()

    def vector_search(self, query: str, top_k: int = 10) -> List[Dict]:
        query_vector = self.embed_query(query)

        response = self.collection.query.near_vector(
            near_vector=query_vector,
            limit=top_k,
            return_metadata=MetadataQuery(distance=True),
        )

        results = []

        for obj in response.objects:
            item = obj.properties
            item["vector_distance"] = obj.metadata.distance
            item["score"] = 1.0 - obj.metadata.distance
            results.append(item)

        return results

    def bm25_search(self, query: str, top_k: int = 10) -> List[Dict]:
        tokens = tokenize(query)
        scores = self.bm25.get_scores(tokens)

        ranked = sorted(
            zip(self.chunks, scores),
            key=lambda x: x[1],
            reverse=True,
        )[:top_k]

        results = []

        for chunk, score in ranked:
            item = dict(chunk)
            item["bm25_score"] = float(score)
            item["score"] = float(score)
            results.append(item)

        return results

    def hybrid_search(
        self,
        query: str,
        vector_top_k: int = 20,
        bm25_top_k: int = 20,
        final_top_k: int = 10,
    ) -> List[Dict]:
        # Retrieve candidates from both systems
        vector_results = self.vector_search(query, vector_top_k)
        bm25_results = self.bm25_search(query, bm25_top_k)

        # Merge by chunk_id
        merged = {}

        for result in vector_results + bm25_results:
            chunk_id = result["chunk_id"]

            if chunk_id not in merged:
                merged[chunk_id] = result
            else:
                merged[chunk_id]["score"] += result["score"]

        # Sort by combined score
        ranked = sorted(
            merged.values(),
            key=lambda x: x["score"],
            reverse=True,
        )

        return ranked[:final_top_k]

    def close(self):
        self.client.close()


def main():
    retriever = HybridRetriever()

    try:
        query = "What is this zoo about?"
        results = retriever.hybrid_search(query)

        print(f"Query: {query}")
        print()

        for i, result in enumerate(results, 1):
            print(f"{i}. {result['source']}")
            print(result["text"][:200])
            print("-" * 80)

    finally:
        retriever.close()


if __name__ == "__main__":
    main()