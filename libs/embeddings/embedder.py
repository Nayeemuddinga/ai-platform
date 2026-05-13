from pathlib import Path
import json
from typing import List

from sentence_transformers import SentenceTransformer

INPUT_FILE = Path("data/processed/chunks.jsonl")
OUTPUT_FILE = Path("data/processed/embeddings.jsonl")

MODEL_NAME = "BAAI/bge-small-en-v1.5"
BATCH_SIZE = 32


class Embedder:
    def __init__(self, model_name: str = MODEL_NAME):
        print(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return self.model.encode(
            texts,
            batch_size=BATCH_SIZE,
            show_progress_bar=True,
            normalize_embeddings=True,
        ).tolist()


def load_chunks() -> List[dict]:
    chunks = []

    with INPUT_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            chunks.append(json.loads(line))

    return chunks


def save_embeddings(records: List[dict]):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def main():
    chunks = load_chunks()
    print(f"Loaded {len(chunks)} chunks")

    embedder = Embedder()
    results = []

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]
        texts = [chunk["text"] for chunk in batch]

        vectors = embedder.embed_batch(texts)

        for chunk, vector in zip(batch, vectors):
            chunk["embedding"] = vector
            results.append(chunk)

        print(
            f"Embedded {min(start + BATCH_SIZE, len(chunks))}/{len(chunks)} chunks"
        )

    save_embeddings(results)

    if results:
        dimension = len(results[0]["embedding"])
        print(f"Embedding dimension: {dimension}")

    print(f"Saved output to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()