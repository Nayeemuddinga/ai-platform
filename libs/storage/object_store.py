from pathlib import Path
import os

from dotenv import load_dotenv
from minio import Minio

load_dotenv()

RAW_DIR = Path("data/raw")


def get_client() -> Minio:
    return Minio(
        endpoint=os.getenv("MINIO_ENDPOINT", "localhost:9000"),
        access_key=os.getenv("MINIO_ACCESS_KEY", "minioadmin"),
        secret_key=os.getenv("MINIO_SECRET_KEY", "minioadmin123"),
        secure=os.getenv("MINIO_SECURE", "false").lower() == "true",
    )


def get_bucket_name() -> str:
    return os.getenv("MINIO_BUCKET", "documents")


def ensure_bucket(client: Minio, bucket: str):
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)
        print(f"Created bucket: {bucket}")


def upload_documents():
    client = get_client()
    bucket = get_bucket_name()

    ensure_bucket(client, bucket)

    files = [p for p in RAW_DIR.rglob("*") if p.is_file()]
    print(f"Found {len(files)} files to upload")

    for path in files:
        object_name = path.name

        client.fput_object(
            bucket_name=bucket,
            object_name=object_name,
            file_path=str(path),
        )

        print(f"Uploaded: {path.name}")


def main():
    upload_documents()
    print("All documents uploaded to MinIO")


if __name__ == "__main__":
    main()