from pathlib import Path
import json
import os

import psycopg2
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

DOCUMENTS_FILE = Path("data/processed/documents.jsonl")
CHUNKS_FILE = Path("data/processed/chunks.jsonl")


def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "knowledge"),
        user=os.getenv("POSTGRES_USER", "ai_user"),
        password=os.getenv("POSTGRES_PASSWORD", "ai_password"),
    )


def load_jsonl(path: Path):
    records = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))
    return records


def insert_documents(cursor, documents):
    for doc in documents:
        cursor.execute(
            """
            INSERT INTO documents (
                document_id, filename, file_type, size_bytes
            )
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (document_id) DO NOTHING
            """,
            (
                doc["document_id"],
                doc["filename"],
                doc["file_type"],
                doc["size_bytes"],
            ),
        )


def insert_chunks(cursor, chunks):
    for chunk in chunks:
        cursor.execute(
            """
            INSERT INTO chunks (
                chunk_id, document_id, chunk_index, source
            )
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (chunk_id) DO NOTHING
            """,
            (
                chunk["chunk_id"],
                chunk["document_id"],
                chunk["chunk_index"],
                chunk["source"],
            ),
        )


def main():
    documents = load_jsonl(DOCUMENTS_FILE)
    chunks = load_jsonl(CHUNKS_FILE)

    print(f"Loaded {len(documents)} documents")
    print(f"Loaded {len(chunks)} chunks")

    conn = get_connection()

    try:
        with conn:
            with conn.cursor() as cursor:
                insert_documents(cursor, documents)
                insert_chunks(cursor, chunks)

        print("Metadata successfully loaded into PostgreSQL")

    finally:
        conn.close()


if __name__ == "__main__":
    main()