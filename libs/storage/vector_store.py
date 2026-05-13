from pathlib import Path
import json
import os

from dotenv import load_dotenv
import weaviate

from weaviate.classes.config import Property, DataType

load_dotenv()

INPUT_FILE = Path("data/processed/embeddings.jsonl")
CLASS_NAME = "DocumentChunk"


def get_client():
    """
    Connect to the local Weaviate instance (v4 client API).
    """
    return weaviate.connect_to_local(
        host="localhost",
        port=8080,
        grpc_port=50051,
    )


def create_schema(client):
    """
    Create the DocumentChunk collection if it does not already exist.
    """
    existing = client.collections.list_all()

    if CLASS_NAME in existing:
        print(f"Schema '{CLASS_NAME}' already exists")
        return

    client.collections.create(
        name=CLASS_NAME,
        vectorizer_config=None,  # We provide our own embeddings
        properties=[
            Property(name="chunk_id", data_type=DataType.TEXT),
            Property(name="document_id", data_type=DataType.TEXT),
            Property(name="chunk_index", data_type=DataType.INT),
            Property(name="text", data_type=DataType.TEXT),
            Property(name="source", data_type=DataType.TEXT),
            Property(name="file_type", data_type=DataType.TEXT),
        ],
    )

    print(f"Created schema '{CLASS_NAME}'")

def load_embeddings():
    """
    Read embeddings.jsonl into memory.
    Each record contains chunk metadata plus an 'embedding' field.
    """
    records = []

    with INPUT_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            records.append(json.loads(line))

    return records


def insert_embeddings(client, records):
    """
    Insert each chunk into Weaviate with its precomputed embedding vector.
    """
    collection = client.collections.get(CLASS_NAME)

    with collection.batch.dynamic() as batch:
        for record in records:
            properties = {
                "chunk_id": record["chunk_id"],
                "document_id": record["document_id"],
                "chunk_index": record["chunk_index"],
                "text": record["text"],
                "source": record["source"],
                "file_type": record["file_type"],
            }

            batch.add_object(
                properties=properties,
                vector=record["embedding"],
            )


def main():
    client = get_client()

    try:
        # Step 1: Ensure the schema exists
        create_schema(client)

        # Step 2: Load embedding records
        records = load_embeddings()
        print(f"Loaded {len(records)} embedding records")

        # Step 3: Insert vectors and metadata
        insert_embeddings(client, records)

        print("Embeddings successfully loaded into Weaviate")

    finally:
        client.close()


if __name__ == "__main__":
    main()