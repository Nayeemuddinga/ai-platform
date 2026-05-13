from pathlib import Path
import json
from typing import Dict, List

from pypdf import PdfReader
from docx import Document


RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
OUTPUT_FILE = PROCESSED_DIR / "documents.jsonl"


def extract_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


def extract_docx(path: Path) -> str:
    doc = Document(str(path))
    paragraphs = [p.text for p in doc.paragraphs]
    return "\n".join(paragraphs).strip()


def extract_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore").strip()


def load_document(path: Path) -> Dict:
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        text = extract_pdf(path)
    elif suffix == ".docx":
        text = extract_docx(path)
    elif suffix in [".txt", ".md"]:
        text = extract_text(path)
    else:
        raise ValueError(f"Unsupported file type: {path.name}")

    return {
        "document_id": path.stem,
        "filename": path.name,
        "file_type": suffix.lstrip('.'),
        "size_bytes": path.stat().st_size,
        "text": text,
    }


def discover_documents() -> List[Path]:
    supported = {".pdf", ".docx", ".txt", ".md"}
    return [p for p in RAW_DIR.rglob("*") if p.is_file() and p.suffix.lower() in supported]


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    files = discover_documents()
    print(f"Found {len(files)} documents")

    with OUTPUT_FILE.open("w", encoding="utf-8", newline="\n") as f:
        for path in files:
            try:
                record = load_document(path)

                # Ensure text is a valid string
                if not isinstance(record["text"], str):
                    record["text"] = str(record["text"])

                # Write exactly one JSON object per line
                line = json.dumps(record, ensure_ascii=False)
                f.write(line + "\n")

                print(f"Processed: {path.name}")

            except Exception as e:
                print(f"Failed: {path.name} -> {e}")

    print(f"Saved output to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()