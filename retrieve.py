"""Query the Chroma collection for chunks relevant to a given product/topic."""

from sentence_transformers import SentenceTransformer

from ingest import EMBED_MODEL, get_chroma_collection

_model = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBED_MODEL)
    return _model


def retrieve(query: str, top_k: int = 5) -> list[str]:
    collection = get_chroma_collection()
    query_embedding = _get_model().encode([query]).tolist()
    results = collection.query(query_embeddings=query_embedding, n_results=top_k)
    return results["documents"][0]
