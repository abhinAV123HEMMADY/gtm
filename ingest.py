"""Chunk data/source_doc.md, embed it, and persist it into a local ChromaDB collection."""

import re
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

DATA_PATH = Path(__file__).parent / "data" / "source_doc.md"
CHROMA_DIR = Path(__file__).parent / "chroma_db"
COLLECTION_NAME = "gtm_source"
EMBED_MODEL = "all-MiniLM-L6-v2"


def chunk_markdown(text: str) -> list[str]:
    """Split on level-2 headers (## ...) so each chunk is one product/event entry."""
    sections = re.split(r"\n(?=## )", text.strip())
    return [s.strip() for s in sections if s.strip()]


def get_chroma_collection():
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(COLLECTION_NAME)


def ingest() -> None:
    collection = get_chroma_collection()
    if collection.count() > 0:
        return

    text = DATA_PATH.read_text()
    chunks = chunk_markdown(text)

    model = SentenceTransformer(EMBED_MODEL)
    embeddings = model.encode(chunks).tolist()

    collection.add(
        ids=[f"chunk-{i}" for i in range(len(chunks))],
        documents=chunks,
        embeddings=embeddings,
    )
    print(f"Ingested {len(chunks)} chunks into '{COLLECTION_NAME}'.")


if __name__ == "__main__":
    ingest()
