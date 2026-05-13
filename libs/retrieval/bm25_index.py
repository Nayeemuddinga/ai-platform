from pathlib import Path
import json
import pickle
from typing import List, Tuple

from rank_bm25 import BM25Okapi

INPUT_FILE = Path("data/processed/chunks.jsonl")
OUTPUT_FILE = Path("data/processed/bm25_index.pkl")


def tokenize(text: str) -> List[str]:
    """
    Simple tokenizer for BM25.
    Lowercases and splits on whitespace.
    """
    return text.lower().split()


def load_chunks() -> List[dict]:
    """
    Load chunk records from chunks.jsonl.
    """
    chunks = []

    with INPUT_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            chunks.append(json.loads(line))

    return chunks


def build_index(chunks: List[dict]) -> Tuple[BM25Okapi, List[dict]]:
    """
    Build the BM25 model and keep the original chunk metadata.
    """
    tokenized_corpus = [tokenize(chunk["text"]) for chunk in chunks]
    bm25 = BM25Okapi(tokenized_corpus)
    return bm25, chunks


def save_index(bm25: BM25Okapi, chunks: List[dict]):
    """
    Persist the index and chunk metadata using pickle.
    """
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("wb") as f:
        pickle.dump(
            {
                "bm25": bm25,
                "chunks": chunks,
            },
            f,
        )


def main():
    chunks = load_chunks()
    print(f"Loaded {len(chunks)} chunks")

    bm25, chunk_metadata = build_index(chunks)
    print("Built BM25 index")

    save_index(bm25, chunk_metadata)
    print(f"Saved index to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()