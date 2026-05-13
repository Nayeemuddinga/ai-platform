from pathlib import Path
import json
from typing import Dict, List
from uuid import uuid4

INPUT_FILE = Path("data/processed/documents.jsonl")
OUTPUT_FILE = Path("data/processed/chunks.jsonl")

CHUNK_SIZE = 5000      # characters (simple approximation)
CHUNK_OVERLAP = 500    # characters


def split_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """
    Split text into overlapping windows.
    """
    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        start = end - overlap

    return chunks


def create_chunk_records(document: Dict) -> List[Dict]:
    """
    Convert one document into multiple chunk records.
    """
    text_chunks = split_text(document["text"])
    records = []

    for index, chunk_text in enumerate(text_chunks):
        records.append(
            {
                "chunk_id": str(uuid4()),
                "document_id": document["document_id"],
                "chunk_index": index,
                "text": chunk_text,
                "source": document["filename"],
                "file_type": document["file_type"],
                "size_bytes": document["size_bytes"],
            }
        )

    return records


def load_documents() -> List[Dict]:
    """
    Read documents.jsonl into memory.
    """
    documents = []

    with INPUT_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            documents.append(json.loads(line))

    return documents


def main():
    documents = load_documents()
    all_chunks = []

    print(f"Loaded {len(documents)} documents")

    for document in documents:
        chunk_records = create_chunk_records(document)
        all_chunks.extend(chunk_records)
        print(f"Chunked {document['filename']} into {len(chunk_records)} chunks")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as f:
        for chunk in all_chunks:
            json.dump(chunk, f, ensure_ascii=False)
            f.write("\n")

    print(f"Created {len(all_chunks)} chunks")
    print(f"Saved output to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()